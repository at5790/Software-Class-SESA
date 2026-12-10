// numbers with commas, like 9,800
export function formatCount(n) {
  return n.toLocaleString('en-US')
}

export function formatPercent(n) {
  return `${n}%`
}
