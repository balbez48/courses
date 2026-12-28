import { Outlet } from 'react-router-dom';
import { Header } from './Header';

export function Layout() {
  return (
    <>
      <Header />
      <main style={{ padding: 24 }}>
        <Outlet />   {/* сюда подставляется текущая страница */}
      </main>
    </>
  );
}


