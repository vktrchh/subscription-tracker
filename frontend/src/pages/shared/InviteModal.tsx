import { Button, Group, Modal, Stack, Text, TextInput } from '@mantine/core';
import { useState } from 'react';

// Приглашение участника по e-mail (F_Share_2, F_Share_3).
// Проверку на «уже приглашён» делаю здесь по списку на экране, чтобы человек увидел ошибку сразу.
// моментик: настоящие ограничения (максимум участников, нельзя пригласить себя, что если такого пользователя
// ещё нет в системе) решает бэк. Его ответ 400 надо будет показывать под этим полем, а я пока не знаю
// ни кода, ни текста ошибки.
export function InviteModal(props: {
  opened: boolean;
  onClose: () => void;
  existingEmails: string[];
  onInvite: (email: string) => void;
}) {
  const [email, setEmail] = useState('');
  const [error, setError] = useState<string | null>(null);

  const submit = () => {
    const value = email.trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return setError('Введите корректный e-mail');
    if (props.existingEmails.map((e) => e.toLowerCase()).includes(value)) return setError('Этот человек уже в подписке или приглашён');
    props.onInvite(value);
    setEmail('');
    props.onClose();
  };

  return (
    <Modal opened={props.opened} onClose={props.onClose} title="Пригласить участника" centered>
      <Stack gap="md">
        <Text size="sm" c="dimmed">
          Мы отправим приглашение на эту почту. Участник появится в подписке, когда примет его.
        </Text>
        <TextInput
          label="E-mail"
          placeholder="name@example.com"
          value={email}
          onChange={(e) => {
            setEmail(e.currentTarget.value);
            setError(null);
          }}
          error={error}
          inputMode="email"
          data-autofocus
        />
        <Group justify="flex-end" gap="xs">
          <Button variant="default" onClick={props.onClose}>
            Отмена
          </Button>
          <Button onClick={submit}>Отправить приглашение</Button>
        </Group>
      </Stack>
    </Modal>
  );
}
