// A single team per server. No accounts or demo data are bundled with the app.
const fs = require('node:fs')
const path = require('node:path')
const crypto = require('node:crypto')
const express = require('express')
module.exports = function notebook(app) {
  app.use('/field-log', express.static(path.join(__dirname, 'field-log')))
  if (!process.env.TEAM_USERS || !process.env.TEAM_FILE) return
  const file = path.resolve(process.env.TEAM_FILE)
  const users = JSON.parse(process.env.TEAM_USERS)
  if (
    !Array.isArray(users) ||
    !users.length ||
    users.some(
      (u) =>
        !u.name ||
        !['engineer', 'supervisor'].includes(u.role) ||
        typeof u.token !== 'string' ||
        u.token.length < 32,
    ) ||
    new Set(users.map((u) => u.token)).size !== users.length
  )
    throw Error('Invalid TEAM_USERS')
  for (const root of ['field-log', 'public', '.git']) {
    const dir = path.resolve(__dirname, root)
    if (file === dir || file.startsWith(dir + path.sep)) throw Error('Use a private TEAM_FILE')
  }
  const digest = (s) => crypto.createHash('sha256').update(s).digest()
  const route = '/api/notebook'
  app.use(route, (req, res, next) => {
    res.set('Cache-Control', 'no-store')
    const auth = digest(req.headers.authorization || '')
    const user = users.find((u) => crypto.timingSafeEqual(auth, digest('Bearer ' + u.token)))
    if (!user) return res.sendStatus(401)
    res.locals.user = { name: user.name, write: user.role === 'engineer' }
    if (req.method !== 'GET' && !res.locals.user.write) return res.sendStatus(403)
    next()
  })
  const current = () =>
    fs.existsSync(file)
      ? JSON.parse(fs.readFileSync(file, 'utf8'))
      : { rev: 0, book: { schema: 1, active: '', farms: [] } }
  app.get(route, (req, res) => res.json({ ...current(), ...res.locals.user }))
  app.put(route, express.json({ limit: '5mb' }), (req, res) => {
    const { rev, book } = req.body || {}
    if (
      !Number.isSafeInteger(rev) ||
      book?.schema !== 1 ||
      typeof book.active !== 'string' ||
      !Array.isArray(book.farms) ||
      !book.farms.every(
        (f) =>
          typeof f?.name === 'string' &&
          typeof f.id === 'string' &&
          Array.isArray(f.zones) &&
          Array.isArray(f.logs),
      )
    )
      return res.sendStatus(400)
    const prev = current()
    if (prev.rev !== rev) return res.sendStatus(409)
    const tmp = file + '.' + crypto.randomUUID()
    try {
      fs.writeFileSync(tmp, JSON.stringify({ rev: rev + 1, book }), { mode: 0o600, flag: 'wx' })
      if (prev.rev) fs.copyFileSync(file, file + '.previous')
      fs.renameSync(tmp, file)
      res.json({ rev: rev + 1 })
    } finally {
      fs.rmSync(tmp, { force: true })
    }
  })
  app.use(route, (err, req, res, next) =>
    res.sendStatus(err.status === 413 ? 413 : err.status === 400 ? 400 : 500),
  )
}
