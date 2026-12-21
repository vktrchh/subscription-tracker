import {ActionIcon, Avatar, Button, Group, Stack, Text} from '@mantine/core';
import {IconX} from '@tabler/icons-react';
import {formatMoney} from '../../components/money';
import type {Member, MemberStatus, SharedSubscription} from '../../mocks/shared';
import {palette} from '../../theme';
import {methodLabels} from './splitMath';

// Статусы пишем словами (цвет один не должен нести смысл).
const statusText: Record<MemberStatus, string> = {
    pending: 'Ждёт ответа',
    accepted: 'В подписке',
    declined: 'Отклонил(а) приглашение',
};

type Props = {
    sub: SharedSubscription;
    currentUserId: number;
    onInvite: () => void;
    onSplit: () => void;
    onKick: (m: Member) => void;
    onLeave: () => void;
};

// Карточка общей подписки. У владельца есть кнопки «Пригласить», «Способ деления», «Исключить»,
// у участника — его доля и «Выйти» (F_Share_10–F_Share_12). Цвет карточки пока по роли:
// у владельца жёлтая, у участника серая. Потом можно по категории, как в календаре на обзоре.
export function SharedCard({sub, currentUserId, onInvite, onSplit, onKick, onLeave}: Props) {
    const isOwner = sub.role === 'owner';
    const mine = sub.members.find((m) => m.userId === currentUserId);

    return (
        <Stack gap="sm" p="md"
               style={{background: isOwner ? palette.yellow : palette.grey, color: palette.onColor, borderRadius: 28}}>
            <Group justify="space-between" align="flex-start" wrap="nowrap">
                <div style={{minWidth: 0}}>
                    <Text fw={800} size="xl" lh={1.15} inherit>
                        {sub.name}
                    </Text>
                    <Text size="sm" inherit style={{opacity: 0.75}}>
                        {sub.category} · {formatMoney(sub.price, sub.currency)}, {sub.periodLabel}
                    </Text>
                    <Text size="sm" inherit style={{opacity: 0.75}}>
                        {isOwner ? 'Вы владелец' : `Владелец: ${sub.ownerName}`} ·
                        деление: {methodLabels[sub.splitMethod].toLowerCase()}
                    </Text>
                </div>
            </Group>

            {/* Моя доля крупно (F_Share_10: «отображать долю участника»). */}
            {mine?.share && (
                <div>
                    <Text size="xs" fw={600} inherit style={{opacity: 0.75}}>
                        Ваша доля
                    </Text>
                    <Text fw={800} inherit style={{fontSize: 'clamp(1.6rem, 7vw, 2.2rem)', lineHeight: 1.1}}>
                        {formatMoney(mine.share, sub.currency)}
                    </Text>
                </div>
            )}

            <Stack gap={8} mt={4}>
                {sub.members.map((m) => (
                    <Group key={m.userId} justify="space-between" wrap="nowrap" gap="xs">
                        <Group gap="xs" wrap="nowrap" style={{minWidth: 0}}>
                            <Avatar size="sm" color="dark" variant="filled">
                                {m.name.slice(0, 1).toUpperCase()}
                            </Avatar>
                            <div style={{minWidth: 0}}>
                                <Text size="sm" fw={700} inherit style={{overflowWrap: 'anywhere'}}>
                                    {m.name}
                                    {m.isOwner && !isOwner ? ' (владелец)' : ''}
                                </Text>
                                <Text size="xs" inherit style={{opacity: 0.7}}>
                                    {m.isOwner ? 'Владелец' : statusText[m.status]}
                                </Text>
                            </div>
                        </Group>
                        <Group gap={6} wrap="nowrap">
                            <Text size="sm" fw={700} inherit style={{whiteSpace: 'nowrap'}}>
                                {m.share ? formatMoney(m.share, sub.currency) : '—'}
                            </Text>
                            {isOwner && !m.isOwner && m.status !== 'declined' && (
                                <ActionIcon
                                    variant="filled"
                                    color="dark"
                                    size="sm"
                                    radius="xl"
                                    onClick={() => onKick(m)}
                                    aria-label={m.status === 'pending' ? `Отозвать приглашение: ${m.name}` : `Исключить: ${m.name}`}
                                    title={m.status === 'pending' ? 'Отозвать приглашение' : 'Исключить'}
                                >
                                    <IconX size={14}/>
                                </ActionIcon>
                            )}
                        </Group>
                    </Group>
                ))}
            </Stack>

            <Group gap="xs" mt={4}>
                {isOwner ? (
                    <>
                        <Button color="dark" size="sm" onClick={onInvite}>
                            Пригласить
                        </Button>
                        <Button
                            color="dark"
                            variant="white"
                            size="sm"
                            onClick={onSplit}
                            disabled={sub.members.filter((m) => m.status === 'accepted').length < 2}
                        >
                            Способ деления
                        </Button>
                    </>
                ) : (
                    <Button color="dark" size="sm" onClick={onLeave}>
                        Выйти из подписки
                    </Button>
                )}
            </Group>
        </Stack>
    );
}
