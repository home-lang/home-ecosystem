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

function computeRepoParity(checks: any[] = []) {
  const paired = new Map<string, { candidate?: string; reference?: string }>()
  for (const check of checks) {
    if ((check.lane === 'candidate' || check.lane === 'reference') && check.label) {
      const entry = paired.get(check.label) || {}
      entry[check.lane as 'candidate' | 'reference'] = check.status || 'unknown'
      paired.set(check.label, entry)
    }
  }
  let matched = 0
  let bothPassed = 0
  let homeGaps = 0
  let homeGapFailed = 0
  let homeGapUnsupported = 0
  let bothFailed = 0
  const bunGapLabels = new Set<string>()
  for (const [label, pair] of paired) {
    if (!pair.candidate || !pair.reference) continue
    matched += 1
    if (pair.reference === 'passed' && pair.candidate === 'passed') {
      bothPassed += 1
    } else if (pair.reference === 'passed' && pair.candidate !== 'passed') {
      homeGaps += 1
      bunGapLabels.add(label)
      if (pair.candidate === 'unsupported') homeGapUnsupported += 1
      else if (pair.candidate === 'failed') homeGapFailed += 1
    } else if (pair.reference !== 'passed' && pair.candidate !== 'passed') {
      bothFailed += 1
    }
  }
  const bunPassed = bothPassed + homeGaps
  const parityRate = bunPassed > 0 ? Math.round((bothPassed / bunPassed) * 1000) / 10 : null
  return { matched, bunPassed, bothPassed, homeGaps, homeGapFailed, homeGapUnsupported, bothFailed, parityRate, bunGapLabels }
}

export function makeModel(snapshot: any) {
  const records = new Map(snapshot.records.map((r: any) => [r.name, r]))
  const latestHome = snapshot.live?.['home-lang/home']?.head_sha || snapshot.live?.['home-lang/home-ecosystem']?.head_sha
  const priority = ['stacksjs/stacks', 'stacksjs/stx', 'pantry-pm/pantry']
  const precomputedPerRepo = snapshot.analysis?.per_repo_parity || {}

  let aggMatched = 0
  let aggBunPassed = 0
  let aggBothPassed = 0
  let aggHomeGaps = 0
  let aggHomeGapFailed = 0
  let aggHomeGapUnsupported = 0
  let aggBothFailed = 0

  const rows = snapshot.inventory.selected.map((selected: any) => {
    const record: any = records.get(selected.full_name)
    const name = selected.full_name
    const [owner, shortName] = name.split('/')
    const status = record?.status || 'unknown'
    const candidate = record?.lanes?.candidate || {}
    const count = Object.values(candidate).reduce((a: number, b: any) => a + b, 0)
    const passed = candidate.passed || 0
    const passRate = count > 0 ? Math.round((passed / count) * 100) : null
    const runtimeSha = record?.home_sha || record?.engine_sha
    const isLegacyBaseline = Boolean(record?.source?.repository === 'zig-utils/zig-js' || record?.source?.repository === 'zig-utils/zig-js-ecosystem')
    const homeCommitSha = isLegacyBaseline ? (record?.provenance?.home_ref || runtimeSha) : runtimeSha

    const localParity = computeRepoParity(record?.checks || [])
    const serverParity = precomputedPerRepo[name]
    const bunPassed = serverParity?.bun_passed ?? localParity.bunPassed
    const bothPassed = serverParity?.both_passed ?? localParity.bothPassed
    const homeGaps = serverParity?.home_gaps ?? localParity.homeGaps
    const parityRate = serverParity?.parity_rate ?? localParity.parityRate

    aggMatched += localParity.matched
    aggBunPassed += localParity.bunPassed
    aggBothPassed += localParity.bothPassed
    aggHomeGaps += localParity.homeGaps
    aggHomeGapFailed += localParity.homeGapFailed
    aggHomeGapUnsupported += localParity.homeGapUnsupported
    aggBothFailed += localParity.bothFailed

    const checks = (record?.checks || []).map((check: any, idx: number) => {
      const lane = check.lane || 'unknown'
      const checkStatus = check.status || 'unknown'
      const isBunGap = lane === 'candidate' && localParity.bunGapLabels.has(check.label)
      return {
        ...check,
        idx,
        label: check.label || 'Unnamed check',
        lane,
        status: checkStatus,
        statusLabel: labels[checkStatus] || checkStatus,
        secondsLabel: Number.isFinite(check.seconds) ? `${check.seconds.toFixed(2)}s` : '—',
        reason: check.reason || '',
        diagnostic: check.diagnostic || '',
        failureCategory: check.failure_category || '',
        failureSignature: check.failure_signature || '',
        isBunGap,
      }
    })
    const checkLanes = [...new Set(checks.map((c: any) => c.lane))].sort()
    const checkStatuses = [...new Set(checks.map((c: any) => c.status))].sort()

    return {
      name, owner, shortName, status, label: labels[status],
      language: selected.language || 'Other',
      href: `./repos/${name.replace('/', '--')}/`,
      sourceUrl: `https://github.com/${name}`,
      candidate: laneSummary(candidate), candidateCount: count, candidatePassed: passed,
      passRate, passRateLabel: passRate !== null ? `${passRate}%` : '—',
      bunPassed, bothPassed, homeGaps, hasGaps: homeGaps > 0,
      parityRate, parityRateLabel: parityRate !== null ? `${parityRate}%` : '—',
      reference: laneSummary(record?.lanes?.reference),
      native: laneSummary(record?.lanes?.['native-zig'] || record?.lanes?.native),
      hasNative: Boolean(record?.lanes?.['native-zig'] || record?.lanes?.native),
      homeSha: homeCommitSha?.slice(0, 8) || '—',
      fullHomeSha: homeCommitSha,
      engine: runtimeSha?.slice(0, 8) || '—', sha: record?.sha?.slice(0, 8) || '—',
      fullEngine: runtimeSha, fullSha: record?.sha,
      isLegacyBaseline,
      hasProvenance: Boolean(record?.provenance?.suite_ref && (record?.provenance?.home_sha || record?.provenance?.home_ref)),
      scopes: record?.scopes || 0, measured: date(record?.source?.measured_at),
      priorHome: Boolean(record && latestHome && homeCommitSha && homeCommitSha !== latestHome),
      source: record?.source, provenance: record?.provenance,
      checks,
      checkLanes,
      checkStatuses,
      clientChecks: checks.map((c: any) => ({
        idx: c.idx,
        lane: c.lane,
        status: c.status,
        isBunGap: c.isBunGap,
        text: `${c.label} ${c.reason} ${c.diagnostic} ${c.failureSignature}`.toLowerCase(),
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

  const rawParity = snapshot.analysis?.parity
  const parityBunPassed = rawParity?.bun_passed ?? aggBunPassed
  const parityBothPassed = rawParity?.both_passed ?? aggBothPassed
  const parityHomeGaps = rawParity?.home_gaps ?? aggHomeGaps
  const parityRate = rawParity?.parity_rate ?? (parityBunPassed > 0 ? Math.round((parityBothPassed / parityBunPassed) * 1000) / 10 : null)
  const parity = {
    matchedChecks: rawParity?.matched_checks ?? aggMatched,
    bunPassed: parityBunPassed,
    bothPassed: parityBothPassed,
    homeGaps: parityHomeGaps,
    homeGapFailed: rawParity?.home_gap_failed ?? aggHomeGapFailed,
    homeGapUnsupported: rawParity?.home_gap_unsupported ?? aggHomeGapUnsupported,
    bothFailed: rawParity?.both_failed ?? aggBothFailed,
    parityRate,
    parityRateLabel: parityRate !== null ? `${parityRate}%` : '—',
    topGapRepos: (rawParity?.top_gap_repos || rows
      .filter((r: any) => r.homeGaps > 0)
      .sort((a: any, b: any) => b.homeGaps - a.homeGaps || a.name.localeCompare(b.name))
      .slice(0, 8)
      .map((r: any) => ({ name: r.name, home_gaps: r.homeGaps, bun_passed: r.bunPassed, both_passed: r.bothPassed, parity_rate: r.parityRate }))
    ).slice(0, 8).map((item: any) => ({
      name: item.name,
      href: `./repos/${item.name.replace('/', '--')}/`,
      homeGaps: item.home_gaps,
      bunPassed: item.bun_passed,
      bothPassed: item.both_passed,
      parityRateLabel: item.parity_rate !== null && item.parity_rate !== undefined ? `${item.parity_rate}%` : '—',
    })),
  }

  const rawCategories = snapshot.analysis?.taxonomy?.categories || []
  const maxBlockerChecks = rawCategories.reduce((m: number, c: any) => Math.max(m, c.checks || 0), 0) || 1
  const blockers = rawCategories.slice(0, 8).map((c: any) => ({
    category: c.category,
    label: c.label,
    checks: c.checks,
    repos: c.repos,
    bunPassingChecks: c.bun_passing_checks || 0,
    widthPct: Math.max(4, Math.round(((c.checks || 0) / maxBlockerChecks) * 100)),
  }))

  const owners = [...new Set(rows.map((r: any) => r.owner))].sort()
  const orgStats = owners.map((owner: string) => {
    const group = rows.filter((r: any) => r.owner === owner)
    const candTotal = group.reduce((s: number, r: any) => s + r.candidateCount, 0)
    const candPass = group.reduce((s: number, r: any) => s + r.candidatePassed, 0)
    const bunPass = group.reduce((s: number, r: any) => s + r.bunPassed, 0)
    const bothPass = group.reduce((s: number, r: any) => s + r.bothPassed, 0)
    const gaps = group.reduce((s: number, r: any) => s + r.homeGaps, 0)
    const partial = group.filter((r: any) => r.status !== 'passed' && r.candidatePassed > 0).length
    const passedRepos = group.filter((r: any) => r.status === 'passed').length
    return {
      owner,
      repos: group.length,
      passedRepos,
      partial,
      homeGaps: gaps,
      candPass,
      candTotal,
      passRateLabel: candTotal > 0 ? `${Math.round((candPass / candTotal) * 100)}%` : '—',
      parityLabel: bunPass > 0 ? `${Math.round((bothPass / bunPass) * 100)}%` : '—',
    }
  }).sort((a: any, b: any) => b.repos - a.repos || a.owner.localeCompare(b.owner))

  const rawHistory: any[] = Array.isArray(snapshot.history) ? snapshot.history : []
  const trendW = 640
  const trendH = 160
  const padX = 36
  const padTop = 18
  const padBottom = 26
  const plotW = trendW - padX * 2
  const plotH = trendH - padTop - padBottom
  const maxRateRaw = rawHistory.reduce((m, p) => Math.max(m, Number(p.pass_rate) || 0), 0)
  const yMax = Math.min(100, Math.max(25, Math.ceil((maxRateRaw + 4) / 10) * 10))
  const trendPoints = rawHistory.map((p, idx) => {
    const x = rawHistory.length > 1
      ? Math.round((padX + (idx / (rawHistory.length - 1)) * plotW) * 10) / 10
      : Math.round((padX + plotW / 2) * 10) / 10
    const rate = Number(p.pass_rate) || 0
    const y = Math.round((padTop + plotH - (rate / yMax) * plotH) * 10) / 10
    return {
      ...p,
      x,
      y,
      shortSha: (p.home_sha || '').slice(0, 8),
      commitUrl: p.home_sha ? `https://github.com/home-lang/home/commit/${p.home_sha}` : '',
      rateLabel: `${rate.toFixed(1)}%`,
      tooltip: `${p.date || ''} · home ${(p.home_sha || '').slice(0, 8)} · ${(p.candidate_passed || 0).toLocaleString('en-US')}/${(p.candidate_total || 0).toLocaleString('en-US')} (${rate.toFixed(1)}%)`,
    }
  })
  const polyline = trendPoints.map(p => `${p.x},${p.y}`).join(' ')
  const areaPoints = trendPoints.length > 1
    ? `${trendPoints[0].x},${padTop + plotH} ${polyline} ${trendPoints[trendPoints.length - 1].x},${padTop + plotH}`
    : ''
  const yTicks = [0, Math.round(yMax / 2), yMax].map(val => ({
    label: `${val}%`,
    y: Math.round((padTop + plotH - (val / yMax) * plotH) * 10) / 10,
  }))
  const firstRate = trendPoints.length ? Number(trendPoints[0].pass_rate) || 0 : 0
  const lastRate = trendPoints.length ? Number(trendPoints[trendPoints.length - 1].pass_rate) || 0 : 0
  const delta = Math.round((lastRate - firstRate) * 10) / 10
  const trend = {
    hasData: trendPoints.length >= 2,
    width: trendW,
    height: trendH,
    padX,
    plotRight: trendW - padX,
    points: trendPoints,
    recentPoints: trendPoints.slice(-6).reverse(),
    polyline,
    areaPoints,
    yTicks,
    firstLabel: `${firstRate.toFixed(1)}%`,
    latestLabel: `${lastRate.toFixed(1)}%`,
    peakLabel: `${maxRateRaw.toFixed(1)}%`,
    deltaLabel: `${delta >= 0 ? '+' : ''}${delta.toFixed(1)} pp`,
    deltaPositive: delta >= 0,
  }

  return {
    rows, counts, measured, candidateChecks, candidatePassed, overallPassRate, total: rows.length,
    parity, blockers, orgStats, trend,
    owners,
    priorities: rows.filter((r: any) => priority.includes(r.name)),
    statuses: ['failed', 'unsupported', 'not-run', 'blocked', 'passed', 'native-only', 'not-applicable', 'unknown']
      .map(status => ({ status, label: labels[status], count: counts[status] })),
    runs: Object.entries(snapshot.live || {}).map(([repository, run]: [string, any]) => ({
      repository, ...run, sha: run.head_sha?.slice(0, 8),
      state: run.status === 'completed' ? run.conclusion : run.status.replaceAll('_', ' '),
      stateClass: run.status === 'completed' ? (run.conclusion === 'success' ? 'passed' : 'failed') : 'pending',
      completed: run.jobs.filter((j: any) => j.status === 'completed').length, total: run.jobs.length,
    })),
    generated: date(snapshot.generated_at), warnings: snapshot.warnings || [],
    inventoryDate: snapshot.inventory.generated_at, cutoff: snapshot.inventory.activity_cutoff,
    exclusions: snapshot.inventory.excluded_owners.join(', '),
    latestHome: latestHome?.slice(0, 8) || 'Unknown',
    clientRows: rows.map((r: any) => ({ name: r.name, owner: r.owner, status: r.status, hasGaps: r.hasGaps })),
  }
}
