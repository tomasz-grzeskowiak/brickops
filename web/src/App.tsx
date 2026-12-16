import { BrowserRouter, Route, Routes } from 'react-router'
import { Layout } from './components/Layout'
import Home from './pages/Home'
import CaseStudy from './pages/CaseStudy'
import FlowLab from './pages/FlowLab'
import Portfolio from './pages/Portfolio'
import Governance from './pages/Governance'
import Toolkit from './pages/Toolkit'
import About from './pages/About'
import NotFound from './pages/NotFound'

export default function App() {
  return (
    <BrowserRouter basename={import.meta.env.BASE_URL.replace(/\/$/, '') || '/'}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="case-study" element={<CaseStudy />} />
          <Route path="flow-lab" element={<FlowLab />} />
          <Route path="portfolio" element={<Portfolio />} />
          <Route path="governance" element={<Governance />} />
          <Route path="toolkit" element={<Toolkit />} />
          <Route path="about" element={<About />} />
          <Route path="*" element={<NotFound />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
