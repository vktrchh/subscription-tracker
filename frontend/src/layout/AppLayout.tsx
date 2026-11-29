import { AppShell, Burger, Group, NavLink, Title } from '@mantine/core';
import { useDisclosure } from '@mantine/hooks';
import { NavLink as RouterLink, Outlet } from 'react-router-dom';
import { ru } from '../i18n/ru';

// ВОПРОС: набор пунктов меню придуман по модулям из HLD (Calc, Sub, Share, Rep, Acc).
// Надо сверить с ФС, как должна выглядеть навигация, и с тем, что делает Valmiro в #18/#19.
const links = [
  { to: '/', label: ru.nav.dashboard },
  { to: '/subscriptions', label: ru.nav.subscriptions },
  { to: '/shared', label: ru.nav.shared },
  { to: '/reports', label: ru.nav.reports },
  { to: '/settings', label: ru.nav.settings },
];

export function AppLayout() {
  const [opened, { toggle, close }] = useDisclosure();

  return (
    <AppShell
      header={{ height: 56 }}
      // На узких экранах меню сворачивается — иначе на 360 px будет горизонтальная прокрутка (NF_Usab_2).
      navbar={{ width: 220, breakpoint: 'sm', collapsed: { mobile: !opened } }}
      padding="md"
    >
      <AppShell.Header>
        <Group h="100%" px="md">
          <Burger opened={opened} onClick={toggle} hiddenFrom="sm" size="sm" />
          <Title order={4}>{ru.app.title}</Title>
        </Group>
      </AppShell.Header>
      <AppShell.Navbar p="xs">
        {links.map((l) => (
          <NavLink key={l.to} component={RouterLink} to={l.to} label={l.label} onClick={close} end={l.to === '/'} />
        ))}
      </AppShell.Navbar>
      <AppShell.Main>
        <Outlet />
      </AppShell.Main>
    </AppShell>
  );
}
