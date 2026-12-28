// The offline report, dashboard and replay all use the same source list.
const modelURLs = /*URLS*/{};
function modelLink(key, label) {
  const url = modelURLs[key];
  const el = document.createElement(url ? 'a' : 'span');
  el.textContent = label;
  if (url) {
    el.className = 'model-link';
    el.href = url;
    el.target = '_blank';
    el.rel = 'noopener noreferrer';
    el.title = '在新标签页打开模型来源';
  }
  return el;
}
for (const el of document.querySelectorAll('[data-source]')) {
  el.replaceWith(modelLink(el.dataset.source, el.textContent));
}
