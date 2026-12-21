import {Button, Group, Text} from '@mantine/core';
import {formatMoney} from '../../components/money';
import type {Invitation} from '../../mocks/shared';
import {palette} from '../../theme';

// Приглашение, которое пришло мне (F_Share_4): можно принять или отклонить.
// Цена тут полная. моментик: какую долю получу, пока никто не знает: способ деления задаёт владелец, и до принятия
// моей доли в данных нет. Если в ФС нужно показывать «примерная доля», это надо попросить у бэка отдельным полем.
export function InvitationCard(props: { inv: Invitation; busy: boolean; onAccept: () => void; onDecline: () => void }) {
    const {inv} = props;
    return (
        <div style={{background: palette.lime, color: palette.onColor, borderRadius: 24, padding: 16}}>
            <Text fw={800} size="lg" lh={1.2} inherit>
                {inv.subscriptionName}
            </Text>
            <Text size="sm" inherit style={{opacity: 0.8}}>
                {inv.ownerName} приглашает вас в подписку: {formatMoney(inv.price, inv.currency)}, {inv.periodLabel}
            </Text>
            <Group mt="sm" gap="xs">
                <Button color="dark" size="sm" onClick={props.onAccept} disabled={props.busy}>
                    Принять
                </Button>
                <Button variant="white" color="dark" size="sm" onClick={props.onDecline} disabled={props.busy}>
                    Отклонить
                </Button>
            </Group>
        </div>
    );
}
