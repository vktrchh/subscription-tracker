import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './layout/AppLayout';
import { Dashboard } from './pages/Dashboard';
import { Placeholder } from './pages/Placeholder';
import { Shared } from './pages/Shared';
import { ru } from './i18n/ru';
// 1. Import your new Settings page
import Settings from './pages/Settings'; 

export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="subscriptions" element={<Placeholder title={ru.nav.subscriptions} />} />
        <Route path="shared" element={<Shared />} />
        <Route path="reports" element={<Placeholder title={ru.nav.reports} />} />
        
        {/* 2. Replace the Placeholder with your actual Settings component */}
        <Route path="settings" element={<Settings />} /> 
        
        <Route path="*" element={<Placeholder title={ru.errors.notFound} />} />
      </Route>
    </Routes>
  );
}