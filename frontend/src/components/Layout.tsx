import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import Topbar from './Topbar'

export default function Layout() {
  const [menuOpen, setMenuOpen] = useState(false)
  return <div className="min-h-screen bg-[#f5f7fb]"><Sidebar open={menuOpen} onClose={() => setMenuOpen(false)}/><div className="min-h-screen lg:pl-[260px]"><Topbar onMenu={() => setMenuOpen(true)}/><main className="mx-auto max-w-[1600px] p-4 md:p-8"><Outlet/></main></div></div>
}