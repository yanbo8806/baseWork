/** Tenant entry resolution is completed before either frontend imports its authenticated stores. */
export interface TenantEntry {
  id: number
  name: string
  base: string
  brand: Record<string, any>
}

export function tenantId(value: unknown): number {
  const text = String(value ?? '')
  const id = /^[1-9][0-9]*$/.test(text) ? Number(text) : 0
  if (!Number.isSafeInteger(id) || id <= 0) throw new Error('企业入口无效，请核对链接')
  return id
}

/** A Storage adapter whose iteration and clear operations cannot touch another tenant. */
export function scopedStorage(storage: Storage, prefix: string): Storage {
  const keys = () => Array.from({ length: storage.length }, (_, i) => storage.key(i))
    .filter((key): key is string => key !== null && key.startsWith(prefix))
  return {
    get length() { return keys().length },
    key(index) { return keys()[index]?.slice(prefix.length) ?? null },
    getItem(key) { return storage.getItem(prefix + key) },
    setItem(key, value) { storage.setItem(prefix + key, value) },
    removeItem(key) { storage.removeItem(prefix + key) },
    clear() { keys().forEach(key => storage.removeItem(key)) }
  }
}

export class TenantSession {
  private entry?: TenantEntry
  private pending?: Promise<TenantEntry>
  private readonly app: 'pc' | 'h5'
  private readonly apiBase: string
  private readonly root: string
  private fixedTenant?: number
  get standalone(): boolean { return this.fixedTenant !== undefined }

  constructor(app: 'pc' | 'h5', apiBase: string, root = '/') {
    this.app = app
    this.apiBase = apiBase.replace(/\/$/, '')
    this.root = '/' + root.split('/').filter(Boolean).join('/')
    if (this.root === '/') this.root = ''
  }

  get current(): TenantEntry {
    if (!this.entry) throw new Error('企业入口尚未初始化')
    return this.entry
  }

  get prefix(): string { return 'work:v2:' + this.app + ':tenant:' + this.current.id + ':' }
  storage(storage: Storage): Storage { return scopedStorage(storage, this.prefix) }
  base(id: number): string {
    if (this.standalone) {
      if (tenantId(id) !== this.fixedTenant) throw new Error('普通版仅限本企业使用')
      return this.root + '/'
    }
    return this.root + '/t/' + tenantId(id) + '/'
  }
  path(path = '', id = this.current.id): string { return this.base(id) + path.replace(/^\/+/, '') }
  loginUrl(id = this.current.id): string { return location.origin + this.path(this.app === 'pc' ? 'login' : '', id) }

  private async publicRequest(path: string): Promise<any> {
    const response = await fetch(this.apiBase + path, { credentials: 'omit', cache: 'no-store', signal: AbortSignal.timeout(10000) })
    if (!response.ok) throw new Error('企业入口暂时无法连接，请重试')
    const result = await response.json()
    if (result.code !== 0) throw new Error('无法识别企业入口，请核对链接或企业名称')
    return result.data
  }

  async resolveName(name: string): Promise<number> {
    if (this.standalone) {
      if (name.trim() !== this.current.name) throw new Error('普通版不支持切换企业')
      return this.current.id
    }
    const value = name.trim()
    if (!value) throw new Error('请输入企业名称')
    const id = await this.publicRequest('/system/tenant/get-id-by-name?name=' + encodeURIComponent(value))
    if (!id) throw new Error('企业不存在，请核对企业名称')
    return tenantId(id)
  }

  initialize(): Promise<TenantEntry> {
    return this.pending ||= this.resolveEntry()
  }

  private async resolveEntry(): Promise<TenantEntry> {
    // Runtime policy: exactly the same frontend artifact serves SaaS and single-enterprise installs.
    // Do not silently fall back on a failed policy request: deploy matching backend/frontend releases.
    const deployment = await this.publicRequest('/work/deployment')
    if (!deployment || !['saas', 'standalone'].includes(deployment.mode)) throw new Error('无法确认部署版本，请检查前后端版本是否匹配')
    if (deployment.mode === 'standalone') this.fixedTenant = tenantId(deployment.tenantId)
    const url = new URL(location.href)
    const relative = this.root && url.pathname.startsWith(this.root + '/') ? url.pathname.slice(this.root.length) : url.pathname
    const match = relative.match(/^\/t\/([^/]+)(\/.*)?$/)
    const legacyName = url.searchParams.get('tenantName')?.trim()
    let id: number
    if (this.fixedTenant !== undefined) {
      id = this.fixedTenant
      if (match && tenantId(match[1]) !== id) throw new Error('普通版不支持访问其他企业')
      for (const selector of ['tenantId', 'tenant-id']) {
        if (url.searchParams.has(selector) && tenantId(url.searchParams.get(selector)) !== id) throw new Error('普通版不支持切换企业')
      }
      if (url.searchParams.has('visitTenantId') || url.searchParams.has('visit-tenant-id')) throw new Error('普通版不支持跨企业访问')
    }
    else if (match) id = tenantId(match[1])
    else if (legacyName) id = await this.resolveName(legacyName)
    else {
      const tenant = await this.publicRequest('/system/tenant/get-by-website?website=' + encodeURIComponent(location.host))
      id = tenant ? tenantId(tenant.id) : 1
    }
    const brand = await this.publicRequest('/work/brand/public?tenantId=' + id)
    if (Number(brand?.tenantId) !== id || !brand?.tenantName) throw new Error('该企业不存在、已停用或已到期，请联系管理员')
    if (this.standalone && legacyName && legacyName !== brand.tenantName) throw new Error('普通版不支持切换企业')
    this.entry = { id, name: brand.tenantName, base: this.base(id), brand }
    // Retain a stable selector on every URL, including reloads, bookmarks and copied business links.
    // The selector never supplies credentials. Unknown or disabled tenants cannot fall back to an existing login.
    url.pathname = this.path(match ? match[2] || '/' : relative || '/')
    url.searchParams.delete('tenantName')
    if (this.standalone) { url.searchParams.delete('tenantId'); url.searchParams.delete('tenant-id') }
    history.replaceState(history.state, '', url.pathname + url.search + url.hash)
    return this.entry
  }
}

export function showTenantEntryError(error: unknown) {
  const container = document.getElementById('app')
  if (!container) return
  const panel = document.createElement('div')
  panel.style.cssText = 'font:16px system-ui;max-width:540px;margin:15vh auto;padding:32px;line-height:1.8'
  const title = document.createElement('h1')
  title.textContent = '无法打开企业工作台'
  title.style.fontSize = '24px'
  const detail = document.createElement('p')
  detail.textContent = error instanceof Error ? error.message : '企业入口加载失败，请重试'
  const retry = document.createElement('button')
  retry.textContent = '重新加载'
  retry.onclick = () => location.reload()
  const link = document.createElement('a')
  link.href = '/login'
  link.textContent = '返回统一登录入口'
  link.style.marginLeft = '24px'
  panel.append(title, detail, retry, link)
  container.replaceChildren(panel)
}
