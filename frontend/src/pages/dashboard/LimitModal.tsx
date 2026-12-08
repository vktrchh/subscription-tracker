import { Button, Group, Modal, Stack, Text, TextInput } from '@mantine/core';
import { useState } from 'react';
import { currencySymbol } from '../../components/money';
import { palette } from '../../theme';
import { checkLimit } from './limit';

type Props = {
  opened: boolean;
  onClose: () => void;
  currentLimit: string | null;
  currency: string;
  // Сюда придёт готовая строка вида "4000.00" или null, если лимит убрали.
  onSave: (limit: string | null) => void;
};

// Окно, где пользователь задаёт или убирает месячный лимит (F_Calc_12).
// Само сохранение делает useSaveLimit() (src/api/overview.ts), окно только отдаёт ему значение.
// моментик: окно закрывается сразу, не дожидаясь ответа бэка. Если бэк ответит ошибкой (например,
// validation_error), пользователь этого не увидит. Надо дождаться ответа и показать ошибку в окне.
export function LimitModal({ opened, onClose, currentLimit, currency, onSave }: Props) {
  const [value, setValue] = useState(currentLimit ?? '');
  const [error, setError] = useState<string | null>(null);

  const handleSave = () => {
    const result = checkLimit(value);
    if (!result.ok) {
      setError(result.error);
      return;
    }
    onSave(result.value);
    onClose();
  };

  const handleRemove = () => {
    onSave(null);
    onClose();
  };

  return (
    <Modal opened={opened} onClose={onClose} title="Месячный лимит расходов" centered>
      <Stack gap="md">
        <Text size="sm" c="dimmed">
          Когда расходы за месяц превысят эту сумму, на обзоре появится предупреждение.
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
          data-autofocus
        />
        <Group justify="space-between" wrap="wrap">
          <Button variant="subtle" color="gray" onClick={handleRemove} disabled={currentLimit === null}>
            Убрать лимит
          </Button>
          <Group gap="xs">
            <Button variant="default" onClick={onClose}>
              Отмена
            </Button>
            <Button onClick={handleSave} style={{ background: palette.yellow, color: palette.onColor }}>
              Сохранить
            </Button>
          </Group>
        </Group>
      </Stack>
    </Modal>
  );
}
