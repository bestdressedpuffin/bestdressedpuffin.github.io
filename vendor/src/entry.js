// The site editor's on-page text editor: Milkdown (ProseMirror) set up for the site's Markdown.
// Built into ../milkdown.js by build.mjs; editor.html calls window.SiteEditor.create().
import { Editor, rootCtx, defaultValueCtx, editorViewCtx, commandsCtx, remarkStringifyOptionsCtx } from "@milkdown/kit/core";
import { commonmark, toggleStrongCommand, toggleEmphasisCommand, wrapInHeadingCommand, turnIntoTextCommand,
  toggleBulletListCommand, toggleOrderedListCommand } from "@milkdown/kit/preset/commonmark";
import { gfm } from "@milkdown/kit/preset/gfm";
import { history } from "@milkdown/kit/plugin/history";
import { clipboard } from "@milkdown/kit/plugin/clipboard";
import { $nodeSchema, $remark, $prose, getMarkdown, replaceAll } from "@milkdown/kit/utils";
import { Plugin, TextSelection } from "@milkdown/kit/prose/state";
import { Decoration, DecorationSet } from "@milkdown/kit/prose/view";

let pictureUrl = ref => ref;

// A paragraph holding only pictures is a figure: the picture with its caption (the Markdown alt text) under it.
const isBlank = n => n.type === "text" && !n.value.trim();
const figures = $remark("site-figures", () => () => tree => {
  const walk = parent => {
    if (!parent.children) return;
    parent.children = parent.children.flatMap(child => {
      const kids = child.type === "paragraph" ? child.children.filter(k => !isBlank(k) && k.type !== "break") : [];
      if (kids.length && kids.every(k => k.type === "image"))
        return kids.map(k => ({ type: "figure", url: k.url, alt: k.alt || "" }));
      walk(child);
      return [child];
    });
  };
  walk(tree);
});

const figureSchema = $nodeSchema("figure", () => ({
  group: "block", content: "text*", marks: "", defining: true, isolating: true,
  attrs: { src: { default: "" } },
  parseDOM: [{ tag: "figure[data-ref]", getAttrs: dom => ({ src: dom.getAttribute("data-ref") }) }],
  toDOM: node => ["figure", { "data-ref": node.attrs.src },
    ["div", { class: "pic", contenteditable: "false" },
      ["img", { src: pictureUrl(node.attrs.src), alt: "" }],
      ["button", { type: "button", class: "pic-x", title: "Take this picture out of the post" }, "Remove"]],
    ["figcaption", { "data-empty": "Write a caption" }, 0]],
  parseMarkdown: {
    match: node => node.type === "figure",
    runner: (state, node, type) => {
      state.openNode(type, { src: node.url });
      if (node.alt) state.addText(node.alt);
      state.closeNode();
    },
  },
  toMarkdown: {
    match: node => node.type.name === "figure",
    runner: (state, node) => {
      state.openNode("paragraph");
      state.addNode("image", undefined, undefined,
        { title: "", url: node.attrs.src, alt: node.textContent.replace(/[\[\]\n]/g, "") });
      state.closeNode();
    },
  },
}));

// Marks the paragraphs build.py's strip_notes leaves off a post or retrospective. The page's style only shows the
// box for posts: pitch and front-page text is published whole.
function isNote(node) {
  if (node.type.name !== "paragraph" || !node.textContent.trim()) return false;
  const text = node.textContent.trim().toLowerCase();
  if (/^(a note before posting|note for whoever|notes for whoever)/.test(text)) return true;
  let all = true, plain = false;
  node.forEach(child => {
    if (child.type.name !== "text" || !child.marks.some(m => m.type.name === "emphasis")) all = false;
    if (child.type.name === "text" && child.text.startsWith("*")) plain = true;
  });
  return all && !plain;
}

const notes = $prose(() => new Plugin({
  props: {
    decorations: state => {
      const marked = [];
      state.doc.forEach((node, offset) => {
        if (isNote(node)) marked.push(Decoration.node(offset, offset + node.nodeSize,
          { class: "note", "data-note": "Private note: left off the website" }));
      });
      // build.py's load_pitch drops a pitch table's empty header row; the page's style hides it for pitches only
      state.doc.descendants((node, pos) => {
        if (node.type.name === "table_header_row" && !node.textContent.trim())
          marked.push(Decoration.node(pos, pos + node.nodeSize, { class: "no-head" }));
        return node.type.name === "table" || node.type.name === "table_header_row" ? node.type.name === "table" : false;
      });
      return DecorationSet.create(state.doc, marked);
    },
  },
}));

// Enter in a caption ends it and starts a paragraph after the picture; the Remove button deletes the picture.
const figureBehaviour = $prose(() => new Plugin({
  props: {
    handleKeyDown: (view, event) => {
      const { $from } = view.state.selection;
      if (event.key !== "Enter" || $from.parent.type.name !== "figure") return false;
      const end = $from.after();
      const tr = view.state.tr.insert(end, view.state.schema.nodes.paragraph.create());
      view.dispatch(tr.setSelection(TextSelection.create(tr.doc, end + 1)).scrollIntoView());
      return true;
    },
    handleDOMEvents: {
      mousedown: (view, event) => {
        const button = event.target.closest?.(".pic-x");
        if (!button) return false;
        const at = view.posAtDOM(button.closest("figure"), 0) - 1;
        const node = view.state.doc.nodeAt(at);
        if (node?.type.name === "figure") view.dispatch(view.state.tr.delete(at, at + node.nodeSize));
        event.preventDefault();
        return true;
      },
    },
  },
}));

function create({ root, markdown, picture, changed }) {
  pictureUrl = picture || pictureUrl;
  const watch = $prose(() => new Plugin({ view: () => ({ update: (v, before) => changed?.(!before.doc.eq(v.state.doc)) }) }));
  const made = Editor.make()
    .config(ctx => {
      ctx.set(rootCtx, root);
      ctx.set(defaultValueCtx, markdown);
      // the dash and one space the files already use for lists
      ctx.update(remarkStringifyOptionsCtx, options => ({ ...options, bullet: "-", listItemIndent: "one" }));
    })
    .use(commonmark).use(gfm).use(history).use(clipboard)
    .use(figures).use(figureSchema).use(notes).use(figureBehaviour).use(watch)
    .create();
  let editor = null;
  const view = () => editor.action(ctx => ctx.get(editorViewCtx));
  const run = (command, payload) => editor.action(ctx => ctx.get(commandsCtx).call(command.key, payload));
  const api = {
    ready: made.then(e => { editor = e; return api; }),
    // Empty paragraphs would serialize to nothing, so they go before the text is read.
    tidy() {
      const v = view();
      let tr = v.state.tr, removed = false;
      v.state.doc.forEach((node, pos) => {
        if (node.type.name === "paragraph" && !node.content.size && v.state.doc.childCount > 1) {
          tr = tr.delete(tr.mapping.map(pos), tr.mapping.map(pos + node.nodeSize));
          removed = true;
        }
      });
      if (removed) v.dispatch(tr);
    },
    markdown() { api.tidy(); return editor.action(getMarkdown()); },
    // The visible text of each top-level block with spaces left out: what save checks against build.py's rendering.
    looks() {
      api.tidy();
      const out = [];
      view().state.doc.forEach(node => out.push(node.textContent.replace(/\s+/g, "")));
      return out;
    },
    setMarkdown(text) { editor.action(replaceAll(text)); },
    bold: () => run(toggleStrongCommand),
    italic: () => run(toggleEmphasisCommand),
    heading() { run(api.state().heading ? turnIntoTextCommand : wrapInHeadingCommand, 3); },
    bullets: () => run(toggleBulletListCommand),
    numbers: () => run(toggleOrderedListCommand),
    // Link the selection, or insert the address as the link's text when nothing is selected. "" removes the link.
    link(href) {
      const v = view(), { from, to, empty } = v.state.selection, type = v.state.schema.marks.link;
      let tr = v.state.tr;
      if (!href) tr = tr.removeMark(from, to, type);
      else if (empty) tr = tr.insertText(href, from).addMark(from, from + href.length, type.create({ href }));
      else tr = tr.addMark(from, to, type.create({ href }));
      v.dispatch(tr);
      v.focus();
    },
    // After the top-level block holding the cursor, as a figure whose caption is ready to type.
    picture(ref) {
      const v = view(), { $from } = v.state.selection;
      const at = $from.depth ? $from.after(1) : v.state.doc.content.size;
      const tr = v.state.tr.insert(at, v.state.schema.nodes.figure.create({ src: ref }));
      v.dispatch(tr.setSelection(TextSelection.create(tr.doc, at + 1)).scrollIntoView());
      v.focus();
    },
    state() {
      const v = view(), { $from, from, to, empty } = v.state.selection, marks = v.state.schema.marks;
      const has = type => empty ? !!type.isInSet(v.state.storedMarks || $from.marks()) : v.state.doc.rangeHasMark(from, to, type);
      const inside = name => { for (let d = $from.depth; d > 0; d--) if ($from.node(d).type.name === name) return true; return false; };
      return { strong: has(marks.strong), em: has(marks.emphasis), link: has(marks.link),
        heading: $from.parent.type.name === "heading" && $from.parent.attrs.level === 3,
        bullets: inside("bullet_list"), numbers: inside("ordered_list"), figure: $from.parent.type.name === "figure" };
    },
    // Pictures still waiting for a caption.
    uncaptioned() {
      let n = 0;
      view().state.doc.forEach(node => { if (node.type.name === "figure" && !node.textContent.trim()) n++; });
      return n;
    },
    focus: () => view().focus(),
    destroy: () => editor.destroy(),
  };
  return api;
}

window.SiteEditor = { create };
