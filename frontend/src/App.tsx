import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './layout/AppLayout';
import { Dashboard } from './pages/Dashboard';
import { Placeholder } from './pages/Placeholder';
import { Shared } from './pages/Shared';
import { ru } from './i18n/ru';
import Settings from './pages/Settings';
// 1. Import your new Subscriptions page
import Subscriptions from './pages/Subscriptions'; 

export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        
        {/* 2. Replace the Placeholder with the new Subscriptions component */}
        <Route path="subscriptions" element={<Subscriptions />} />
        
        <Route path="shared" element={<Shared />} />
        <Route path="reports" element={<Placeholder title={ru.nav.reports} />} />
        <Route path="settings" element={<Settings />} /> 
        <Route path="*" element={<Placeholder title={ru.errors.notFound} />} />
      </Route>
    </Routes>
  );
}