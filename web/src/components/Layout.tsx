import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { Menu, X } from 'lucide-react'
import { HANDBOOK_URL } from '../lib/config'
import { BrickMark } from './ui'

const NAV = [
  { to: '/case-study', label: 'Case study' },
  { to: '/flow-lab', label: 'Material Flow Lab' },
  { to: '/portfolio', label: 'Portfolio' },
  { to: '/governance', label: 'Governance' },
  { to: '/toolkit', label: 'Toolkit' },
  { to: '/about', label: 'About' },
]

export function Layout() {
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])

  return (
    <div className="flex min-h-screen flex-col">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded focus:bg-white focus:px-3 focus:py-2">
        Skip to content
      </a>
      <header className="sticky top-0 z-40 border-b border-white/10 bg-midnight text-white">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6">
          <Link to="/" className="flex items-center gap-2 font-display text-lg font-bold" aria-label="BrickOps home">
            <BrickMark className="h-5 w-7" />
            BrickOps
          </Link>
          <nav className="hidden gap-1 lg:flex" aria-label="Main">
            {NAV.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                className={({ isActive }) =>
                  `rounded-md px-3 py-1.5 text-sm transition-colors ${isActive ? 'bg-white/10 text-brick' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`
                }
              >
                {n.label}
              </NavLink>
            ))}
            <a href={HANDBOOK_URL} className="rounded-md px-3 py-1.5 text-sm text-slate-300 transition-colors hover:bg-white/5 hover:text-white">
              Handbook
            </a>
          </nav>
          <button className="rounded p-2 lg:hidden" onClick={() => setOpen((o) => !o)} aria-expanded={open} aria-label="Menu">
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
        {open && (
          <nav className="border-t border-white/10 px-4 pb-3 lg:hidden" aria-label="Main mobile">
            {NAV.map((n) => (
              <NavLink key={n.to} to={n.to} onClick={() => setOpen(false)} className={({ isActive }) => `block rounded px-2 py-2 text-sm ${isActive ? 'text-brick' : 'text-slate-200'}`}>
                {n.label}
              </NavLink>
            ))}
            <a href={HANDBOOK_URL} className="block rounded px-2 py-2 text-sm text-slate-200">Handbook</a>
          </nav>
        )}
      </header>
      <main id="main" className="flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-line bg-white">
        <div className="mx-auto max-w-7xl px-4 py-8 text-sm text-steel sm:px-6">
          <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
            <div className="max-w-2xl">
              <div className="flex items-center gap-2 font-display font-bold text-midnight">
                <BrickMark className="h-4 w-6" /> BrickOps · Project Support Kit
              </div>
              <p className="mt-2 text-xs leading-relaxed">
                BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records and
                datasets are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group.
              </p>
            </div>
            <div className="text-xs">
              Built by Tomasz Grzeskowiak · <Link className="underline hover:text-midnight" to="/about">About this project</Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
