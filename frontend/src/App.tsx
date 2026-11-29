import { Route, Routes } from 'react-router-dom';
import { AppLayout } from './layout/AppLayout';
import { Placeholder } from './pages/Placeholder';
import { ru } from './i18n/ru';

// ВОПРОС: пока нет логина (#18), все маршруты открыты. Когда появится /me и сессия —
// добавить защиту маршрутов и редирект на вход. Договориться с Valmiro, кто это делает.
export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Placeholder title={ru.nav.dashboard} />} />
        <Route path="subscriptions" element={<Placeholder title={ru.nav.subscriptions} />} />
        <Route path="shared" element={<Placeholder title={ru.nav.shared} />} />
        <Route path="reports" element={<Placeholder title={ru.nav.reports} />} />
        <Route path="settings" element={<Placeholder title={ru.nav.settings} />} />
        <Route path="*" element={<Placeholder title={ru.errors.notFound} />} />
      </Route>
    </Routes>
  );
}
