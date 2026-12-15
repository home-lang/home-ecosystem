export const labels: Record<string, string> = {
  passed: 'Passed', failed: 'Failing', unsupported: 'Unsupported', 'not-run': 'Not executed',
  unknown: 'Awaiting evidence', 'native-only': 'Native only', blocked: 'Setup blocked',
  'not-applicable': 'Not applicable', 'timed-out': 'Timed out', 'memory-exceeded': 'Memory limit',
}

export function date(value?: string) {
  return value ? new Date(value).toISOString().replace('T', ' ').slice(0, 16) + ' UTC' : 'No measurement yet'
}

export function laneSummary(counts: Record<string, number> = {}) {
  const total = Object.values(counts).reduce((a, b) => a + b, 0)
  if (!total) return 'No checks recorded'
  return Object.entries(counts).map(([status, count]) => `${count} ${labels[status]?.toLowerCase() || status}`).join(' · ')
}

export function makeModel(snapshot: any) {
  const records = new Map(snapshot.records.map((r: any) => [r.name, r]))
  const latestHome = snapshot.live['home-lang/home']?.head_sha || snapshot.live['home-lang/home-ecosystem']?.head_sha
  const priority = ['stacksjs/stacks', 'stacksjs/stx', 'pantry-pm/pantry']
  const rows = snapshot.inventory.selected.map((selected: any) => {
    const record: any = records.get(selected.full_name)
    const name = selected.full_name
    const [owner, shortName] = name.split('/')
    const status = record?.status || 'unknown'
    const candidate = record?.lanes.candidate || {}
    const count = Object.values(candidate).reduce((a: number, b: any) => a + b, 0)
    const passed = candidate.passed || 0
    const passRate = count > 0 ? Math.round((passed / count) * 100) : null
    const runtimeSha = record?.home_sha || record?.engine_sha
    const isLegacyBaseline = Boolean(record?.source?.repository === 'zig-utils/zig-js' || record?.source?.repository === 'zig-utils/zig-js-ecosystem')
    const homeCommitSha = isLegacyBaseline ? (record?.provenance?.home_ref || runtimeSha) : runtimeSha
    return {
      name, owner, shortName, status, label: labels[status],
      language: selected.language || 'Other',
      href: `./repos/${name.replace('/', '--')}/`,
      sourceUrl: `https://github.com/${name}`,
      candidate: laneSummary(candidate), candidateCount: count, candidatePassed: passed,
      passRate, passRateLabel: passRate !== null ? `${passRate}%` : '—',
      reference: laneSummary(record?.lanes.reference), native: laneSummary(record?.lanes['native-zig'] || record?.lanes.native),
      hasNative: Boolean(record?.lanes['native-zig'] || record?.lanes.native),
      homeSha: homeCommitSha?.slice(0, 8) || '—',
      fullHomeSha: homeCommitSha,
      engine: runtimeSha?.slice(0, 8) || '—', sha: record?.sha?.slice(0, 8) || '—',
      fullEngine: runtimeSha, fullSha: record?.sha,
      isLegacyBaseline,
      hasProvenance: Boolean(record?.provenance?.suite_ref && (record?.provenance?.home_sha || record?.provenance?.home_ref)),
      scopes: record?.scopes || 0, measured: date(record?.source.measured_at),
      priorHome: Boolean(record && latestHome && homeCommitSha && homeCommitSha !== latestHome),
      source: record?.source, provenance: record?.provenance,
      checks: (record?.checks || []).map((check: any) => ({ ...check,
        label: check.label || 'Unnamed check', lane: check.lane || 'unknown',
        statusLabel: labels[check.status] || check.status,
        secondsLabel: Number.isFinite(check.seconds) ? `${check.seconds.toFixed(2)}s` : '—',
        reason: check.reason || '',
      })),
    }
  }).sort((a: any, b: any) => {
    return (priority.includes(a.name) ? priority.indexOf(a.name) - priority.length : 0)
      - (priority.includes(b.name) ? priority.indexOf(b.name) - priority.length : 0) || a.name.localeCompare(b.name)
  })
  const counts = Object.fromEntries(Object.keys(labels).map(key => [key, rows.filter((r: any) => r.status === key).length]))
  const measured = rows.filter((r: any) => r.source).length
  const candidateChecks = rows.reduce((sum: number, r: any) => sum + r.candidateCount, 0)
  const candidatePassed = rows.reduce((sum: number, r: any) => sum + r.candidatePassed, 0)
  const overallPassRate = candidateChecks > 0 ? Math.round((candidatePassed / candidateChecks) * 1000) / 10 : 0
  return {
    rows, counts, measured, candidateChecks, candidatePassed, overallPassRate, total: rows.length,
    owners: [...new Set(rows.map((r: any) => r.owner))].sort(),
    priorities: rows.filter((r: any) => priority.includes(r.name)),
    statuses: ['failed', 'unsupported', 'not-run', 'blocked', 'passed', 'native-only', 'not-applicable', 'unknown']
      .map(status => ({ status, label: labels[status], count: counts[status] })),
    runs: Object.entries(snapshot.live).map(([repository, run]: [string, any]) => ({
      repository, ...run, sha: run.head_sha?.slice(0, 8),
      state: run.status === 'completed' ? run.conclusion : run.status.replaceAll('_', ' '),
      stateClass: run.status === 'completed' ? (run.conclusion === 'success' ? 'passed' : 'failed') : 'pending',
      completed: run.jobs.filter((j: any) => j.status === 'completed').length, total: run.jobs.length,
    })),
    generated: date(snapshot.generated_at), warnings: snapshot.warnings || [],
    inventoryDate: snapshot.inventory.generated_at, cutoff: snapshot.inventory.activity_cutoff,
    exclusions: snapshot.inventory.excluded_owners.join(', '),
    latestHome: latestHome?.slice(0, 8) || 'Unknown',
    clientRows: rows.map((r: any) => ({ name: r.name, owner: r.owner, status: r.status })),
  }
}
