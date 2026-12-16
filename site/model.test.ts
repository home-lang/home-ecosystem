import { expect, test } from 'bun:test'
import { makeModel } from './model'
import { renderTemplate } from '@stacksjs/stx'

test('every selected consumer remains visible, with unknown evidence and separate native/reference lanes', () => {
  const model = makeModel({ generated_at: '2026-12-14T20:00:00Z', warnings: [], live: {},
    inventory: { selected: [{ full_name: 'pantry-pm/pantry' }, { full_name: 'stacksjs/stacks' }], excluded_owners: ['meemalabs'] },
    records: [{ name: 'pantry-pm/pantry', status: 'failed', sha: 'a'.repeat(40), home_sha: 'b'.repeat(40), engine_sha: 'b'.repeat(40),
      source: { measured_at: '2026-12-14T19:00:00Z', repository: 'home-lang/home' },
      lanes: { candidate: { passed: 2, failed: 1 }, reference: { passed: 3 } },
      checks: [
        { label: '.: build', lane: 'candidate', status: 'passed', home_invocations: 1 },
        { label: '.: build', lane: 'reference', status: 'passed' },
        { label: '.: test', lane: 'candidate', status: 'failed', diagnostic: "Cannot find module 'node:http2'" },
        { label: '.: test', lane: 'reference', status: 'passed' },
      ] }],
  })
  expect(model.total).toBe(2)
  expect(model.measured).toBe(1)
  expect(model.counts.passed).toBe(0)
  expect(model.rows[0].name).toBe('stacksjs/stacks')
  expect(model.rows[0].status).toBe('unknown')
  expect(model.rows[1].name).toBe('pantry-pm/pantry')
  expect(model.rows[1].passRate).toBe(67)
  expect(model.rows[1].passRateLabel).toBe('67%')
  expect(model.rows[1].candidate).toBe('2 passed · 1 failing')
  expect(model.rows[1].reference).toBe('3 passed')
  expect(model.parity.bunPassed).toBe(2)
  expect(model.parity.bothPassed).toBe(1)
  expect(model.parity.homeGaps).toBe(1)
  expect(model.parity.parityRateLabel).toBe('50%')
  expect(model.rows[1].hasGaps).toBe(true)
  expect(model.orgStats.length).toBe(2)
  expect(model.trend.hasData).toBe(false)

  const withHistory = makeModel({
    generated_at: '2026-12-16T20:00:00Z', warnings: [], live: {},
    inventory: { selected: [{ full_name: 'stacksjs/stacks' }], excluded_owners: ['meemalabs'] },
    records: [],
    history: [
      { date: '2026-11-09', home_sha: 'a'.repeat(40), candidate_passed: 909, candidate_total: 8751, pass_rate: 10.4 },
      { date: '2026-11-16', home_sha: 'b'.repeat(40), candidate_passed: 1371, candidate_total: 9158, pass_rate: 15.0 },
    ],
  })
  expect(withHistory.trend.hasData).toBe(true)
  expect(withHistory.trend.deltaLabel).toBe('+4.6 pp')
  expect(withHistory.trend.points.length).toBe(2)
})

test('STX escapes untrusted check output and diagnostics instead of executing report content', async () => {
  const html = await renderTemplate(`${import.meta.dir}/views/repository.stx`, { injectCSS: false, context: {
    generated: '2026-12-14', repo: { name: 'test/repo', label: 'Failing', status: 'failed', passRateLabel: '0%',
      parityRateLabel: '0%', homeGaps: 1, bunPassed: 1,
      sourceUrl: 'https://github.com/test/repo',
      checkLanes: ['candidate'], checkStatuses: ['failed'],
      clientChecks: [{ idx: 0, lane: 'candidate', status: 'failed', isBunGap: true, text: 'x' }],
      scopes: 1, checks: [{ idx: 0, label: '<img src=x onerror=alert(1)>', reason: '</td><script>alert(2)</script>',
        diagnostic: '<svg onload=alert(3)>', failureCategory: 'runtime-error', isBunGap: true,
        lane: 'candidate', status: 'failed', statusLabel: 'Failing', secondsLabel: '1s' }] },
  } })
  expect(html).not.toContain('<img src=x onerror=alert(1)>')
  expect(html).not.toContain('</td><script>alert(2)</script>')
  expect(html).not.toContain('<svg onload=alert(3)>')
  expect(html).toContain('&lt;img')
  expect(html).toContain('&lt;svg')
})
