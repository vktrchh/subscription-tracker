import { Container, Paper } from '@mantine/core';
import { NotificationPreferences } from '../components/NotificationPreferences';

export default function Settings() {
  return (
    <Container size="md" py="xl">
      <Paper shadow="sm" p="xl" radius="md" withBorder>
        <NotificationPreferences />
      </Paper>
    </Container>
  );
}