import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';

import { MainPage } from './pages/HomePage';
import { CoursePage } from './pages/CoursePage';
import { CabinetPage } from './pages/CabinetPage';
import { CatalogPage } from './pages/CatalogPage';
import { SertificatePage } from './pages/SertificatePage';

import { AuthProvider } from './pages/auth';
import { RequireAuth } from './pages/RequireAuth';

import { LoginModal } from './pages/LoginModal';
import { Layout } from './components/Layout';

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
          <Routes>
            <Route element={<Layout />}>
              <Route path="/main" element={<MainPage />} />
              
              <Route path="/main" element={<RequireAuth><MainPage /></RequireAuth>} />
              <Route path="/catalog" element={<RequireAuth><CatalogPage /></RequireAuth>} />
              <Route path="/course/:courseId" element={<RequireAuth><CoursePage /></RequireAuth>} />
              <Route path="/cabinet" element={<RequireAuth><CabinetPage /></RequireAuth>} />
              <Route path="/sertificate" element={<RequireAuth><SertificatePage /></RequireAuth>} />
              <Route path="*" element={<Navigate to="/main" replace />} />
            </Route>
          </Routes>
        <LoginModal />
      </BrowserRouter>
    </AuthProvider>
  );
}