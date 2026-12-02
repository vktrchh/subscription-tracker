import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './layout/AppLayout';
import { Dashboard } from './pages/Dashboard';
import { Placeholder } from './pages/Placeholder';
import { Shared } from './pages/Shared';
import { ru } from './i18n/ru';
import Settings from './pages/Settings';
import Subscriptions from './pages/Subscriptions'; 
// 1. Make sure this import exists
import Reports from './pages/Reports'; 

export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="subscriptions" element={<Subscriptions />} />
        <Route path="shared" element={<Shared />} />
        
        {/* 2. Make sure this line is changed from <Placeholder ... /> to <Reports /> */}
        <Route path="reports" element={<Reports />} /> 
        
        <Route path="settings" element={<Settings />} /> 
        <Route path="*" element={<Placeholder title={ru.errors.notFound} />} />
      </Route>
    </Routes>
  );
}