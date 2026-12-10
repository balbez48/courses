import { MainPage } from './pages/HomePage.tsx'
import { CoursePage } from './pages/CoursePage.tsx'
import { CabinetPage } from './pages/CabinetPage.tsx'
import { BrowserRouter, Routes, Route } from 'react-router-dom';

export function App() {

  return (
    <>
      <BrowserRouter>
        <Routes>
          <Route path="/main" element={<MainPage />} />
          <Route path="/course" element={<CoursePage />} />
          <Route path="/cabinet" element={<CabinetPage />} />
        </Routes>
      </BrowserRouter>
    </>
  )
}
