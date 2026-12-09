import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import ModuleDirectory from './pages/ModuleDirectory'
import AgentPage from './pages/AgentPage'
import Clients from './pages/Clients'
import History from './pages/History'
import Reports from './pages/Reports'
import Login from './pages/Login'
import { autonomousAgents, copilots } from './data/mockData'

export default function App() {
  return <Routes>
    <Route path="/login" element={<Login/>}/>
    <Route element={<Layout/>}>
      <Route path="/" element={<Dashboard/>}/>
      <Route path="/autonomous-agents" element={<ModuleDirectory title="Autonomous Agents" description="Run end-to-end accounting and compliance workflows." modules={autonomousAgents} basePath="/autonomous-agents"/>}/>
      <Route path="/autonomous-agents/:slug" element={<AgentPage type="autonomous"/>}/>
      <Route path="/copilots" element={<ModuleDirectory title="CA Co-Pilots" description="AI-assisted tools to analyse financial data and support CA workflows." modules={copilots} basePath="/copilots"/>}/>
      <Route path="/copilots/:slug" element={<AgentPage type="copilot"/>}/>
      <Route path="/clients" element={<Clients/>}/>
      <Route path="/history" element={<History/>}/>
      <Route path="/reports" element={<Reports/>}/>
      <Route path="*" element={<Navigate to="/" replace/>}/>
    </Route>
  </Routes>
}