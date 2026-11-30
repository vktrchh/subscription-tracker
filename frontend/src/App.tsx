import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './layout/AppLayout';
import { Dashboard } from './pages/Dashboard';
import { Placeholder } from './pages/Placeholder';
import { Shared } from './pages/Shared';
import { ru } from './i18n/ru';

// Пока все маршруты открытые, потому что логина ещё нет (#18).
// моментик: когда появится /me и сессия, надо будет закрыть страницы от неавторизованных
// и кидать на вход. Стоит договориться с Шеллером, кто из нас это делает.
export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="subscriptions" element={<Placeholder title={ru.nav.subscriptions} />} />
        <Route path="shared" element={<Shared />} />
        <Route path="reports" element={<Placeholder title={ru.nav.reports} />} />
        <Route path="settings" element={<Placeholder title={ru.nav.settings} />} />
        <Route path="*" element={<Placeholder title={ru.errors.notFound} />} />
      </Route>
    </Routes>
  );
}
