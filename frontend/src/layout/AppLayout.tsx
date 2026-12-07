import { ActionIcon, AppShell, Box, Group, NavLink, Title, Button } from '@mantine/core';
import { IconChartPie, IconHome, IconListDetails, IconSettings, IconUsers, IconLogout } from '@tabler/icons-react';
import { NavLink as RouterLink, Outlet } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';
import { palette } from '../theme';

export function AppLayout() {
  const { t } = useTranslation();
  const { logout } = useAuth();

  const links = [
    { to: '/', label: t('nav.dashboard'), icon: IconHome },
    { to: '/subscriptions', label: t('nav.subscriptions'), icon: IconListDetails },
    { to: '/shared', label: t('nav.shared'), icon: IconUsers },
    { to: '/reports', label: t('nav.reports'), icon: IconChartPie },
    { to: '/settings', label: t('nav.settings'), icon: IconSettings },
  ];

  return (
    <AppShell
      header={{ height: 56 }}
      navbar={{ width: 220, breakpoint: 'sm', collapsed: { mobile: true } }}
      padding="md"
    >
      <AppShell.Header>
        <Group h="100%" px="md" justify="space-between" wrap="nowrap">
          <Title order={4}>{t('app.title')}</Title>
          {/* На телефоне боковая колонка скрыта, а кнопка «Выйти» жила только в ней, поэтому выйти с телефона было нельзя.
              Сделала такую же кнопку-иконку в шапке, она видна только на узких экранах (от 768 px есть колонка). */}
          <ActionIcon
            hiddenFrom="sm"
            variant="subtle"
            color="red"
            size="lg"
            onClick={logout}
            aria-label={t('auth.logout')}
            title={t('auth.logout')}
          >
            <IconLogout size={20} />
          </ActionIcon>
        </Group>
      </AppShell.Header>

      <AppShell.Navbar p="xs" visibleFrom="sm" style={{ display: 'flex', flexDirection: 'column' }}>
        <Box style={{ flex: 1 }}>
          {links.map((l) => (
            <NavLink key={l.to} component={RouterLink} to={l.to} label={l.label} leftSection={<l.icon size={18} />} end={l.to === '/'} />
          ))}
        </Box>
        
        {/* Logout Button */}
        <Button 
          variant="subtle" 
          color="red" 
          leftSection={<IconLogout size={18} />} 
          onClick={logout}
          fullWidth
          justify="flex-start"
          mb="sm"
        >
          {t('auth.logout')}
        </Button>
      </AppShell.Navbar>

      <AppShell.Main pb={{ base: 100, sm: 'md' }}>
        <Outlet />
      </AppShell.Main>

      {/* Mobile Nav (Floating Pill) */}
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