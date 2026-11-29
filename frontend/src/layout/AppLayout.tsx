import { AppShell, Burger, Group, NavLink, Title } from '@mantine/core';
import { useDisclosure } from '@mantine/hooks';
import { NavLink as RouterLink, Outlet } from 'react-router-dom';
import { ru } from '../i18n/ru';

// Пункты меню придумала сама по модулям из хлд (Calc, Sub, Share, Rep, Acc),
// потому что готовой структуры навигации в документе нет.
// моментик: надо сверить с ФС и с тем, что делает Шеллер в #18/#19, чтобы не получилось
// два разных меню.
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
      // На узких экранах меню прячется за бургер, иначе на 360 px вылезет
      // горизонтальная прокрутка, а по NF_Usab_2 её быть не должно.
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
