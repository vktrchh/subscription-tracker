import {Button, Group, Modal, Select, Stack, Text, TextInput} from '@mantine/core';
import {useState} from 'react';
import {formatMoney} from '../../components/money';
import type {SharedSubscription, SplitMethod} from '../../mocks/shared';
import {checkSplit, methodLabels, unitHint} from './splitMath';

// Окно «Способ деления» для владельца (F_Share_5–F_Share_10): выбираем один из четырёх способов
// и, если нужно, задаём значение каждому участнику. Окно показываем только тем, кто уже принял приглашение
// (и самому владельцу), потому что остальным долю пока считать не из чего.
// моментик: хлд не говорит, что делать с теми, кто ещё не ответил на приглашение. Я решила так:
// они в делении не участвуют, а доли пересчитаются, когда они примут. Сверить с ФС.
export function SplitModal(props: {
    loading: boolean;
    opened: boolean;
    onClose: () => void;
    sub: SharedSubscription;
    onSave: (method: SplitMethod, values: Record<number, string>) => void;
}) {
    const {sub} = props;
    const people = sub.members.filter((m) => m.isOwner || m.status === 'accepted');

    const [method, setMethod] = useState<SplitMethod>(sub.splitMethod);
    const [values, setValues] = useState<Record<number, string>>(() =>
        Object.fromEntries(people.map((m) => [m.userId, m.splitValue ?? ''])),
    );
    // Ошибки показываем только после первой попытки сохранить, а сумму (проценты / рубли) — сразу, пока человек печатает.
    const [tried, setTried] = useState(false);

    const check = checkSplit(method, sub.price, people, values);
    const hasErrors = Object.keys(check.rowErrors).length > 0 || check.totalError !== null;

    const save = () => {
        setTried(true);
        if (hasErrors) return;

        const normalizedValues = Object.fromEntries(
            people.map((m) => [
                m.userId,
                (values[m.userId] ?? '').trim().replace(',', '.'),
            ]),
        );

        props.onSave(
            method,
            method === 'equal' ? {} : normalizedValues,
        );
    };

    const placeholder = method === 'shares' ? 'Например, 2' : method === 'percent' ? 'Например, 50' : 'Например, 500';

    return (
        <Modal opened={props.opened} onClose={() => {
            if (!props.loading) props.onClose();
        }} title={`Деление: ${sub.name}`} centered size="md">
            <Stack gap="md">
                <Text size="sm" c="dimmed">
                    Цена подписки: {formatMoney(sub.price, sub.currency)}. Копейки, которые не делятся поровну,
                    достанутся владельцу.
                </Text>

                <Select
                    label="Способ деления"
                    value={method}
                    onChange={(v) => {
                        if (!v) return;
                        setMethod(v as SplitMethod);
                        setTried(false);
                    }}
                    data={(Object.keys(methodLabels) as SplitMethod[]).map((k) => ({value: k, label: methodLabels[k]}))}
                    allowDeselect={false}
                />

                {method === 'equal' && <Text size="sm">Каждый платит одинаково. Ничего вводить не нужно.</Text>}
                {method === 'shares' &&
                    <Text size="sm" c="dimmed">Укажите вес каждого, например 2 и 1: первый платит в два раза
                        больше.</Text>}
                {method === 'percent' &&
                    <Text size="sm" c="dimmed">Укажите, сколько процентов платит каждый. В сумме должно быть ровно 100
                        %.</Text>}
                {method === 'exact' &&
                    <Text size="sm" c="dimmed">Укажите, сколько платит каждый. В сумме должна получиться цена
                        подписки.</Text>}

                {method !== 'equal' &&
                    people.map((m) => (
                        <TextInput
                            key={m.userId}
                            label={m.name}
                            description={m.isOwner && m.name !== 'Вы' ? 'Владелец' : undefined}
                            placeholder={placeholder}
                            rightSection={<Text size="xs" c="dimmed">{unitHint[method]}</Text>}
                            rightSectionWidth={60}
                            value={values[m.userId] ?? ''}
                            onChange={(e) => setValues((prev) => ({...prev, [m.userId]: e.currentTarget.value}))}
                            error={tried ? check.rowErrors[m.userId] : undefined}
                            inputMode="decimal"
                        />
                    ))}

                {check.totalText && (
                    // Ошибку суммы пишем словами и показываем сразу, не дожидаясь кнопки.
                    <Text size="sm" fw={600} c={check.totalError ? 'red.4' : undefined}
                          role={check.totalError ? 'alert' : undefined}>
                        {check.totalError ?? check.totalText}
                    </Text>
                )}

                <Group justify="flex-end" gap="xs">
                    <Button variant="default" onClick={props.onClose} disabled={props.loading}>
                        Отмена
                    </Button>
                    <Button
                        onClick={save}
                        loading={props.loading}
                        disabled={tried && hasErrors}
                    >
                        Сохранить
                    </Button>
                </Group>
            </Stack>
        </Modal>
    );
}
