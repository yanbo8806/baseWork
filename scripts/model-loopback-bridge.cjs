// TCP passthrough preserves authentication, streaming and cancellation without logging payloads.
const net = require('node:net')
const [listenPort, targetPort] = process.argv.slice(2).map(Number)
if (
  ![listenPort, targetPort].every(
    (port) => Number.isInteger(port) && port >= 1024 && port <= 65535
  ) ||
  listenPort === targetPort
) {
  throw new Error('Provide two different unprivileged ports')
}
const sockets = new Set()
const server = net.createServer((client) => {
  const upstream = net.createConnection({ host: '::1', port: targetPort })
  sockets.add(client)
  sockets.add(upstream)
  const close = () => {
    client.destroy()
    upstream.destroy()
    sockets.delete(client)
    sockets.delete(upstream)
  }
  client.on('error', close)
  upstream.on('error', close)
  client.on('close', close)
  upstream.on('close', close)
  upstream.once('connect', () => {
    client.pipe(upstream)
    upstream.pipe(client)
  })
})
server.on('error', (error) => {
  console.error('Model loopback bridge:', error.code)
  process.exitCode = 1
})
server.listen(listenPort, '127.0.0.1', () =>
  console.log('Model loopback bridge ready on 127.0.0.1:' + listenPort)
)
for (const signal of ['SIGINT', 'SIGTERM'])
  process.on(signal, () => {
    for (const socket of sockets) socket.destroy()
    server.close()
  })
