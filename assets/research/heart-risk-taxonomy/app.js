document.querySelectorAll('.risk-card code,.category-heading code').forEach(code => {
  const id = code.closest('[id]').id;
  const link = document.createElement('a');
  link.href = '#' + id;
  link.textContent = code.textContent;
  code.replaceChildren(link);
});
function revealHash() {
  const requested = decodeURIComponent(location.hash.slice(1));
  const aliases = {"G_INT_COPY_008": "G_INT_COPY_003", "A_INT_CASCADE_003": "A_INT_CASCADE_001", "A_INT_CASCADE_004": "A_INT_CASCADE_001", "A_INT_CASCADE_009": "A_INT_CASCADE_001", "G_INT_COPY_011": "G_INT_COPY_003", "G_SYS_EVAL_076": "G_SYS_EVAL_001", "G_INT_SEX_011": "G_INT_SEX_004", "A_SYS_AUTH_021": "A_SYS_AUTH_012", "A_SYS_GOAL_010": "A_SYS_GOAL_005", "G_SYS_EVAL_075": "G_SYS_EVAL_070"};
  const canonical = aliases[requested] || requested;
  const target = document.getElementById(canonical);
  if (requested !== canonical) history.replaceState(null, '', '#' + canonical);
  if (!target || !target.matches('.risk-card,.category,.domain')) return;
  if (target.matches('details')) target.open = true;
  let parent = target.parentElement;
  while (parent) {
    if (parent.matches('details')) parent.open = true;
    parent = parent.parentElement;
  }
  target.scrollIntoView();
}
window.addEventListener('hashchange', revealHash);
revealHash();

// HEART source-taxonomy crosswalk candidates and conservative selection rules.
{const script=document.createElement("script");script.src="mapping-tags.js?v=20261112-cautious-r11";document.head.append(script);}
