import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query';
import {USE_MOCKS} from './config';
import {apiClient} from './client';
import {notifications} from '@mantine/notifications';
import {
    type SharedData,
    type SharedSubscription,
    type SplitMethod,
    mockInvite,
    mockRecalc,
    mockRemoveMember,
    mockShared,
} from '../mocks/shared';

// Хуки для экрана «Общие подписки» (#21). Откуда данные (моки или бэк) решает USE_MOCKS из src/api/config.ts.
// Пути действий взяты из хлд, п. 6.2. Тела запросов и ответов в хлд не описаны, их придумала сама.
// моментик: эндпоинта, который отдаёт список общих подписок и приглашений, в хлд нет вообще (там только действия).
// Я предположила GET /shared, но это надо уточнить у Вики и поправить, когда появится схема OpenAPI.

const KEY = ['shared'] as const;

export function useShared() {
    const qc = useQueryClient();
    return useQuery({
        queryKey: KEY,
        queryFn: () =>
            USE_MOCKS ? Promise.resolve(qc.getQueryData<SharedData>(KEY) ?? mockShared) : apiClient<SharedData>('/shared'),
    });
}

// Общий помощник: в режиме моков меняем кэш руками, на настоящем бэке просто просим данные заново,
// потому что доли пересчитывает он (хлд, п. 4.2), а не интерфейс.
function useAction<V>(
    real: (v: V) => Promise<unknown>,
    mock: (d: SharedData, v: V) => SharedData,
) {
    const qc = useQueryClient();

    return useMutation({
        mutationFn: async (v: V) => {
            if (!USE_MOCKS) await real(v);
            return v;
        },

        onSuccess: async (v) => {
            if (USE_MOCKS) {
                qc.setQueryData<SharedData>(
                    KEY,
                    (d) => mock(d ?? mockShared, v),
                );
            } else {
                await Promise.all([
                    qc.invalidateQueries({queryKey: KEY}),
                    qc.invalidateQueries({queryKey: ['overview']}),
                    qc.invalidateQueries({queryKey: ['subscriptions']}),
                ]);
            }

            notifications.show({
                title: 'Готово',
                message: 'Изменения успешно сохранены',
                color: 'green',
            });
        },

        onError: (error) => {
            const apiError = error as {
                detail?: string;
                fields?: Record<string, string[]>;
            };

            const fieldError = Object.values(apiError.fields ?? {})
                .flat()
                .join('. ');

            notifications.show({
                title: 'Не удалось выполнить действие',
                message: fieldError || apiError.detail || 'Попробуйте ещё раз.',
                color: 'red',
            });
        },
    });
}

const updateSub = (d: SharedData, id: number, fn: (s: SharedSubscription) => SharedSubscription): SharedData => ({
    ...d,
    subscriptions: d.subscriptions.map((s) => (s.id === id ? fn(s) : s)),
});

export function useSharedActions() {
    const makeShared = useAction<{ subId: number }>(
        ({subId}) =>
            apiClient(`/subscriptions/${subId}/share`, {
                method: 'POST',
            }),
        (d, {subId}) => {
            const sub = d.availableSubscriptions.find(
                (s) => s.id === subId,
            );

            if (!sub) return d;

            const shared: SharedSubscription = {
                ...sub,
                role: 'owner',
                ownerName: 'Вы',
                splitMethod: 'equal',
                members: [
                    {
                        userId: d.currentUserId,
                        name: 'Вы',
                        email: 'me@example.com',
                        isOwner: true,
                        status: 'accepted',
                        splitValue: null,
                        share: sub.price,
                    },
                ],
            };

            return {
                ...d,
                availableSubscriptions: d.availableSubscriptions.filter(
                    (s) => s.id !== subId,
                ),
                subscriptions: [...d.subscriptions, shared],
            };
        },
    );
    const invite = useAction<{ subId: number; email: string }>(
        ({subId, email}) => apiClient(`/subscriptions/${subId}/members`, {
            method: 'POST',
            body: JSON.stringify({email})
        }),
        (d, {subId, email}) => updateSub(d, subId, (s) => mockInvite(s, email)),
    );

    const split = useAction<{ subId: number; method: SplitMethod; values: Record<number, string> }>(
        ({subId, method, values}) =>
            apiClient(`/subscriptions/${subId}/split`, {method: 'PUT', body: JSON.stringify({method, values})}),
        (d, {subId, method, values}) => updateSub(d, subId, (s) => mockRecalc(s, method, values)),
    );

    const kick = useAction<{ subId: number; userId: number }>(
        ({subId, userId}) => apiClient(`/subscriptions/${subId}/members/${userId}`, {method: 'DELETE'}),
        (d, {subId, userId}) => updateSub(d, subId, (s) => mockRemoveMember(s, userId)),
    );

    const leave = useAction<{ subId: number }>(
        ({subId}) => apiClient(`/subscriptions/${subId}/leave`, {method: 'POST'}),
        (d, {subId}) => ({...d, subscriptions: d.subscriptions.filter((s) => s.id !== subId)}),
    );

    const decline = useAction<{ invId: number }>(
        ({invId}) => apiClient(`/invitations/${invId}/decline`, {method: 'POST'}),
        (d, {invId}) => ({...d, invitations: d.invitations.filter((i) => i.id !== invId)}),
    );

    const accept = useAction<{ invId: number }>(
        ({invId}) => apiClient(`/invitations/${invId}/accept`, {method: 'POST'}),
        (d, {invId}) => {
            const inv = d.invitations.find((i) => i.id === invId);
            if (!inv) return d;
            // Принятая подписка переезжает в «Я участник». Состав и долю в моках придумываю на ходу;
            // на настоящем бэке всё придёт заново после invalidate.
            const added = mockRecalc(
                {
                    id: 1000 + invId,
                    name: inv.subscriptionName,
                    category: 'Развлечения',
                    price: inv.price,
                    currency: inv.currency,
                    periodLabel: inv.periodLabel,
                    role: 'member',
                    ownerName: inv.ownerName,
                    splitMethod: 'equal',
                    members: [
                        {
                            userId: 77,
                            name: inv.ownerName,
                            email: '',
                            isOwner: true,
                            status: 'accepted',
                            splitValue: null,
                            share: null
                        },
                        {
                            userId: d.currentUserId,
                            name: 'Вы',
                            email: '',
                            isOwner: false,
                            status: 'accepted',
                            splitValue: null,
                            share: null
                        },
                    ],
                },
                'equal',
            );
            return {
                ...d,
                invitations: d.invitations.filter((i) => i.id !== invId),
                subscriptions: [...d.subscriptions, added]
            };
        },
    );

    return {makeShared, invite, split, kick, leave, accept, decline};
}
