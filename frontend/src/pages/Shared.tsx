import {
    Button, Group, Modal, Select,
    SimpleGrid, Stack, Text, Title
} from '@mantine/core';
import {useState} from 'react';
import {useShared, useSharedActions} from '../api/shared';
import {QueryState} from '../components/QueryState';
import type {Member, SharedData} from '../mocks/shared';
import {ru} from '../i18n/ru';
import {ConfirmModal} from './shared/ConfirmModal';
import {InvitationCard} from './shared/InvitationCard';
import {InviteModal} from './shared/InviteModal';
import {SharedCard} from './shared/SharedCard';
import {SplitModal} from './shared/SplitModal';

type Dialog =
    | { kind: 'invite'; subId: number }
    | { kind: 'split'; subId: number }
    | { kind: 'kick'; subId: number; member: Member }
    | { kind: 'leave'; subId: number }
    | null;

// Экран «Общие подписки» (задача #21). Данные и действия идут через src/api/shared.ts:
// моки это или настоящий бэк, решает переключатель в src/api/config.ts.
// моментик: кнопка «Сделать подписку общей» (F_Share_1, POST /subscriptions/{id}/share), скорее всего, должна быть
// в карточке подписки на экране «Подписки» (#19, Шеллер). Тут я её не делала, надо договориться.
// моментик: если действие (пригласить, исключить и т.д.) не прошло, пользователю пока ничего не показываем:
// окна закрываются сразу после нажатия. Надо решить, как показывать такие ошибки.
export function Shared() {
    const {data, isLoading, error, refetch} = useShared();
    return (
        <Stack gap="lg">
            <Title order={2}>{ru.nav.shared}</Title>
            <QueryState isLoading={isLoading} error={error} onRetry={() => void refetch()}>
                {data && <SharedContent data={data}/>}
            </QueryState>
        </Stack>
    );
}

function SharedContent({data}: { data: SharedData }) {
    const act = useSharedActions();
    const [dialog, setDialog] = useState<Dialog>(null);
    const [shareOpened, setShareOpened] = useState(false);
    const [selectedSubId, setSelectedSubId] = useState<string | null>(null);

    const sub = dialog ? data.subscriptions.find((s) => s.id === dialog.subId) : undefined;
    const owned = data.subscriptions.filter((s) => s.role === 'owner');
    const joined = data.subscriptions.filter((s) => s.role === 'member');

    return (
        <>
            {data.invitations.length > 0 && (
                <Stack gap="sm">
                    <Title order={3}>Приглашения</Title>
                    <SimpleGrid cols={{base: 1, md: 2}}>
                        {data.invitations.map((inv) => (
                            <InvitationCard
                                key={inv.id}
                                inv={inv}
                                busy={act.accept.isPending || act.decline.isPending}
                                onAccept={() => act.accept.mutate({invId: inv.id})}
                                onDecline={() => act.decline.mutate({invId: inv.id})}
                            />
                        ))}
                    </SimpleGrid>
                </Stack>
            )}

            <Stack gap="sm">
                <Group justify="space-between">
                    <Title order={3}>Мои общие подписки</Title>

                    <Button
                        disabled={data.availableSubscriptions.length === 0}
                        onClick={() => {
                            setSelectedSubId(null);
                            setShareOpened(true);
                        }}
                    >
                        Сделать подписку общей
                    </Button>
                </Group>
                {owned.length === 0 ? (
                    <Text c="dimmed">У вас пока нет общих подписок.</Text>
                ) : (
                    <SimpleGrid cols={{base: 1, md: 2}}>
                        {owned.map((s) => (
                            <SharedCard
                                key={s.id}
                                sub={s}
                                currentUserId={data.currentUserId}
                                onInvite={() => setDialog({kind: 'invite', subId: s.id})}
                                onSplit={() => setDialog({kind: 'split', subId: s.id})}
                                onKick={(m) => setDialog({kind: 'kick', subId: s.id, member: m})}
                                onLeave={() => undefined}
                            />
                        ))}
                    </SimpleGrid>
                )}
            </Stack>

            {joined.length > 0 && (
                <Stack gap="sm">
                    <Title order={3}>Я участник</Title>
                    <SimpleGrid cols={{base: 1, md: 2}}>
                        {joined.map((s) => (
                            <SharedCard
                                key={s.id}
                                sub={s}
                                currentUserId={data.currentUserId}
                                onInvite={() => undefined}
                                onSplit={() => undefined}
                                onKick={() => undefined}
                                onLeave={() => setDialog({kind: 'leave', subId: s.id})}
                            />
                        ))}
                    </SimpleGrid>
                </Stack>
            )}

            {/* Окна. key со счётчиком состава нужен, чтобы окно деления каждый раз открывалось с актуальными данными. */}
            <Modal
                opened={shareOpened}
                onClose={() => {
                    if (!act.makeShared.isPending) {
                        setShareOpened(false);
                    }
                }}
                title="Сделать подписку общей"
                centered
            >
                <Stack gap="md">
                    <Select
                        label="Подписка"
                        placeholder="Выберите подписку"
                        value={selectedSubId}
                        onChange={setSelectedSubId}
                        disabled={act.makeShared.isPending}
                        data={data.availableSubscriptions.map((s) => ({
                            value: String(s.id),
                            label: s.name,
                        }))}
                    />

                    <Button
                        disabled={!selectedSubId}
                        loading={act.makeShared.isPending}
                        onClick={() => {
                            if (!selectedSubId) return;

                            act.makeShared.mutate(
                                {subId: Number(selectedSubId)},
                                {
                                    onSuccess: () => setShareOpened(false),
                                },
                            );
                        }}
                    >
                        Сделать общей
                    </Button>
                </Stack>
            </Modal>

            {sub && dialog?.kind === 'invite' && (
                <InviteModal
                    opened
                    onClose={() => setDialog(null)}
                    existingEmails={sub.members
                        .filter((m) => m.status !== 'declined')
                        .map((m) => m.email)}
                    loading={act.invite.isPending}
                    onInvite={(email) =>
                        act.invite.mutate(
                            {subId: sub.id, email},
                            {onSuccess: () => setDialog(null)},
                        )
                    }
                />
            )}
            {sub && dialog?.kind === 'split' && (
                <SplitModal
                    key={sub.id + sub.splitMethod + sub.members.length}
                    opened
                    onClose={() => setDialog(null)}
                    sub={sub}
                    loading={act.split.isPending}
                    onSave={(method, values) =>
                        act.split.mutate(
                            {subId: sub.id, method, values},
                            {onSuccess: () => setDialog(null)},
                        )
                    }
                />
            )}
            {sub && dialog?.kind === 'kick' && (
                <ConfirmModal
                    opened
                    onClose={() => setDialog(null)}
                    title={dialog.member.status === 'pending' ? 'Отозвать приглашение?' : 'Исключить участника?'}
                    text={
                        dialog.member.status === 'pending'
                            ? `Приглашение для ${dialog.member.name} будет отозвано.`
                            : `${dialog.member.name} больше не будет в подписке «${sub.name}». Доли остальных участников пересчитаются.`
                    }
                    confirmLabel={dialog.member.status === 'pending' ? 'Отозвать' : 'Исключить'}
                    loading={act.kick.isPending}
                    onConfirm={() =>
                        act.kick.mutate(
                            {subId: sub.id, userId: dialog.member.userId},
                            {onSuccess: () => setDialog(null)},
                        )
                    }
                />
            )}
            {sub && dialog?.kind === 'leave' && (
                <ConfirmModal
                    opened
                    onClose={() => setDialog(null)}
                    title="Выйти из подписки?"
                    text={`Вы больше не будете участвовать в «${sub.name}». У остальных участников доли пересчитаются.`}
                    confirmLabel="Выйти"
                    loading={act.leave.isPending}
                    onConfirm={() =>
                        act.leave.mutate(
                            {subId: sub.id},
                            {onSuccess: () => setDialog(null)},
                        )
                    }
                />
            )}
        </>
    );
}
