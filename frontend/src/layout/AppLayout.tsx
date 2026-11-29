import { AppShell, Box, Group, NavLink, Title } from '@mantine/core';
import { IconChartPie, IconHome, IconListDetails, IconSettings, IconUsers } from '@tabler/icons-react';
import { NavLink as RouterLink, Outlet } from 'react-router-dom';
import { ru } from '../i18n/ru';
import { palette } from '../theme';

// Пункты меню придумала сама по модулям из хлд (Calc, Sub, Share, Rep, Acc),
// потому что готовой структуры навигации в документе нет.
// моментик: надо сверить с ФС и с тем, что делает Шеллер в #18/#19, чтобы не получилось
// два разных меню.
const links = [
  { to: '/', label: ru.nav.dashboard, icon: IconHome },
  { to: '/subscriptions', label: ru.nav.subscriptions, icon: IconListDetails },
  { to: '/shared', label: ru.nav.shared, icon: IconUsers },
  { to: '/reports', label: ru.nav.reports, icon: IconChartPie },
  { to: '/settings', label: ru.nav.settings, icon: IconSettings },
];

// Меню в двух видах, как на референсе: на телефоне — плавающая «таблетка» снизу,
// на широком экране — обычная колонка слева.
export function AppLayout() {
  return (
    <AppShell
      header={{ height: 56 }}
      // Боковая колонка нужна только от 768 px, на узких экранах её нет (иначе горизонтальная прокрутка, NF_Usab_2).
      navbar={{ width: 220, breakpoint: 'sm', collapsed: { mobile: true } }}
      padding="md"
    >
      <AppShell.Header>
        <Group h="100%" px="md">
          <Title order={4}>{ru.app.title}</Title>
        </Group>
      </AppShell.Header>

      <AppShell.Navbar p="xs" visibleFrom="sm">
        {links.map((l) => (
          <NavLink key={l.to} component={RouterLink} to={l.to} label={l.label} leftSection={<l.icon size={18} />} end={l.to === '/'} />
        ))}
      </AppShell.Navbar>

      {/* Внизу запас, чтобы плавающее меню не закрывало последние карточки. */}
      <AppShell.Main pb={{ base: 100, sm: 'md' }}>
        <Outlet />
      </AppShell.Main>

      <Box
        hiddenFrom="sm"
        component="nav"
        aria-label="Основное меню"
        style={{
          position: 'fixed',
          bottom: 16,
          left: '50%',
          transform: 'translateX(-50%)',
          zIndex: 200,
          background: '#111',
          borderRadius: 999,
          padding: 8,
        }}
      >
        <Group gap={6} wrap="nowrap">
          {links.map((l) => (
            <RouterLink
              key={l.to}
              to={l.to}
              end={l.to === '/'}
              aria-label={l.label}
              title={l.label}
              style={({ isActive }) => ({
                width: 44,
                height: 44,
                borderRadius: 999,
                display: 'grid',
                placeItems: 'center',
                color: isActive ? palette.onColor : 'white',
                background: isActive ? palette.yellow : '#2a2a2a',
              })}
            >
              <l.icon size={22} />
            </RouterLink>
          ))}
        </Group>
      </Box>
    </AppShell>
  );
}
