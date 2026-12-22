import {Table, Badge, Text, ActionIcon, Menu} from '@mantine/core';
import {IconDotsVertical, IconTrash, IconPlayerPause, IconPlayerPlay} from '@tabler/icons-react';
import {useTranslation} from 'react-i18next';
import {Subscription} from '../api/types';
import {formatMoney} from './money';

interface Props {
    subscriptions: Subscription[];
    onDelete: (id: string) => void;
    onTogglePause: (id: string, currentStatus: string) => void;
}

const getStatusColor = (status: string) => {
    switch (status) {
        case 'ACTIVE':
            return 'green';
        case 'PAUSED':
            return 'yellow';
        case 'CANCELLED':
            return 'red';
        default:
            return 'gray';
    }
};

export function SubscriptionTable({subscriptions, onDelete, onTogglePause}: Props) {
    const {t} = useTranslation();

    const rows = subscriptions.map((sub) => (
        <Table.Tr key={sub.id}>
            <Table.Td>{sub.name}</Table.Td>
            <Table.Td>{formatMoney(sub.cost, sub.currency)}</Table.Td>
            <Table.Td>{t(`subscriptions.periodicity.${sub.periodicity}`)}</Table.Td>
            <Table.Td>
                {new Date(sub.next_charge_date).toLocaleDateString('ru-RU', {
                    timeZone: 'Europe/Moscow',
                })}
            </Table.Td>
            <Table.Td>
                <Badge color={getStatusColor(sub.status)}>
                    {t(`subscriptions.statuses.${sub.status}`)}
                </Badge>
            </Table.Td>
            <Table.Td>
                <Menu shadow="md" width={200}>
                    <Menu.Target>
                        <ActionIcon variant="subtle" color="gray">
                            <IconDotsVertical size={16}/>
                        </ActionIcon>
                    </Menu.Target>
                    <Menu.Dropdown>
                        <Menu.Item>{t('subscriptions.actions.edit')}</Menu.Item>

                        <Menu.Item
                            leftSection={sub.status === 'PAUSED' ? <IconPlayerPlay size={14}/> :
                                <IconPlayerPause size={14}/>}
                            onClick={() => onTogglePause(sub.id, sub.status)}
                        >
                            {sub.status === 'PAUSED' ? t('subscriptions.actions.resume') : t('subscriptions.actions.pause')}
                        </Menu.Item>

                        <Menu.Item
                            color="red"
                            leftSection={<IconTrash size={14}/>}
                            onClick={() => {
                                if (window.confirm(`${t('subscriptions.actions.confirmDelete')} ${sub.name}?`)) {
                                    onDelete(sub.id);
                                }
                            }}
                        >
                            {t('subscriptions.actions.delete')}
                        </Menu.Item>
                    </Menu.Dropdown>
                </Menu>
            </Table.Td>
        </Table.Tr>
    ));

    return (
        <Table.ScrollContainer minWidth={800}>
            <Table striped highlightOnHover withTableBorder>
                <Table.Thead>
                    <Table.Tr>
                        <Table.Th>{t('subscriptions.table.name')}</Table.Th>
                        <Table.Th>{t('subscriptions.table.cost')}</Table.Th>
                        <Table.Th>{t('subscriptions.table.period')}</Table.Th>
                        <Table.Th>{t('subscriptions.table.nextCharge')}</Table.Th>
                        <Table.Th>{t('subscriptions.table.status')}</Table.Th>
                        <Table.Th>{t('subscriptions.table.actions')}</Table.Th>
                    </Table.Tr>
                </Table.Thead>
                <Table.Tbody>
                    {rows.length > 0 ? rows : (
                        <Table.Tr>
                            <Table.Td colSpan={6}>
                                <Text ta="center" c="dimmed" py="md">{t('subscriptions.table.noData')}</Text>
                            </Table.Td>
                        </Table.Tr>
                    )}
                </Table.Tbody>
            </Table>
        </Table.ScrollContainer>
    );
}