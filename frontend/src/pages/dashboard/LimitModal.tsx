import { Button, Group, Modal, Stack, Text, TextInput } from '@mantine/core';
import { notifications } from '@mantine/notifications';
import { useState } from 'react';
import type { ApiError } from '../../api/client';
import { currencySymbol } from '../../components/money';
import { palette } from '../../theme';
import { checkLimit } from './limit';

type Props = {
  opened: boolean;
  onClose: () => void;
  currentLimit: string | null;
  currency: string;
  saving: boolean;
  onSave: (limit: string | null) => Promise<void>;
};

export function LimitModal({
  opened,
  onClose,
  currentLimit,
  currency,
  saving,
  onSave,
}: Props) {
  const [value, setValue] = useState(currentLimit ?? '');
  const [error, setError] = useState<string | null>(null);

  const save = async (limit: string | null) => {
    setError(null);

    try {
      await onSave(limit);

      notifications.show({
        color: 'green',
        message:
          limit === null
            ? 'Месячный лимит удалён'
            : 'Месячный лимит сохранён',
      });

      onClose();
    } catch (err) {
      const apiError = err as Partial<ApiError> | null;

      setError(
        apiError?.fields?.limit?.[0] ??
          (apiError?.code ? apiError.detail : undefined) ??
          'Не удалось сохранить лимит. Попробуйте ещё раз.',
      );
    }
  };

  const handleSave = () => {
    const result = checkLimit(value);

    if (!result.ok) {
      setError(result.error);
      return;
    }

    void save(result.value);
  };

  return (
    <Modal
      opened={opened}
      onClose={onClose}
      title="Месячный лимит расходов"
      centered
      closeOnEscape={!saving}
      closeOnClickOutside={!saving}
      withCloseButton={!saving}
    >
      <Stack gap="md">
        <Text size="sm" c="dimmed">
          Когда расходы за месяц превысят эту сумму,
          на обзоре появится предупреждение.
        </Text>

        <TextInput
          label={`Сумма лимита, ${currencySymbol(currency)}`}
          placeholder="Например, 5000"
          value={value}
          onChange={(e) => {
            setValue(e.currentTarget.value);
            setError(null);
          }}
          error={error}
          inputMode="decimal"
          disabled={saving}
          data-autofocus
        />

        <Group justify="space-between" wrap="wrap">
          <Button
            variant="subtle"
            color="gray"
            onClick={() => void save(null)}
            disabled={currentLimit === null || saving}
          >
            Убрать лимит
          </Button>

          <Group gap="xs">
            <Button
              variant="default"
              onClick={onClose}
              disabled={saving}
            >
              Отмена
            </Button>

            <Button
              onClick={handleSave}
              loading={saving}
              style={{
                background: palette.yellow,
                color: palette.onColor,
              }}
            >
              Сохранить
            </Button>
          </Group>
        </Group>
      </Stack>
    </Modal>
  );
}