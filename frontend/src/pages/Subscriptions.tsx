import {useState, useMemo} from 'react';
import {Container, Title, Button, Group, Paper, Select, TextInput} from '@mantine/core';
import {IconPlus, IconSearch} from '@tabler/icons-react';
import {useTranslation} from 'react-i18next';
import {SubscriptionTable} from '../components/SubscriptionTable';
import {SubscriptionForm} from '../components/SubscriptionForm';
import {mockSubscriptions} from '../mocks/subscriptions';
import {Subscription} from '../api/types';

export default function Subscriptions() {
    const {t} = useTranslation();

    const [subs, setSubs] = useState<Subscription[]>(mockSubscriptions);
    const [isModalOpen, setIsModalOpen] = useState(false);

    const [statusFilter, setStatusFilter] = useState<string | null>(null);
    const [currencyFilter, setCurrencyFilter] = useState<string | null>(null);
    const [searchQuery, setSearchQuery] = useState('');

    const handleAddSubscription = (values: Partial<Subscription>) => {
        const newSub: Subscription = {
            id: Math.random().toString(),
            name: values.name || '',
            cost: values.cost?.toString() || '0.00',
            currency: values.currency || 'USD',
            periodicity: values.periodicity || 'MONTH',
            status: 'ACTIVE',
            next_charge_date: new Date().toISOString(),
            category_id: null,
        };
        setSubs([...subs, newSub]);
    };

    const handleDelete = (id: string) => {
        setSubs(subs.filter(sub => sub.id !== id));
    };

    const handleTogglePause = (id: string, currentStatus: string) => {
        setSubs(subs.map(sub => {
            if (sub.id === id) {
                return {...sub, status: currentStatus === 'ACTIVE' ? 'PAUSED' : 'ACTIVE'};
            }
            return sub;
        }));
    };

    const filteredSubs = useMemo(() => {
        return subs.filter((sub) => {
            const matchesStatus = statusFilter ? sub.status === statusFilter : true;
            const matchesCurrency = currencyFilter ? sub.currency === currencyFilter : true;
            const matchesSearch = sub.name.toLowerCase().includes(searchQuery.toLowerCase());

            return matchesStatus && matchesCurrency && matchesSearch;
        });
    }, [subs, statusFilter, currencyFilter, searchQuery]);

    return (
        <Container size="lg" py="xl">
            <Group justify="space-between" mb="lg">
                <Title order={2}>{t('subscriptions.title')}</Title>
                <Button
                    leftSection={<IconPlus size={16}/>}
                    color="blue"
                    onClick={() => setIsModalOpen(true)}
                >
                    {t('subscriptions.addButton')}
                </Button>
            </Group>

            <Group mb="md">
                <TextInput
                    placeholder={t('subscriptions.searchPlaceholder')}
                    leftSection={<IconSearch size={16}/>}
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.currentTarget.value)}
                    style={{flex: 1}}
                />
                <Select
                    placeholder={t('subscriptions.filterStatus')}
                    clearable
                    data={[
                        {value: 'ACTIVE', label: t('subscriptions.statuses.ACTIVE')},
                        {value: 'PAUSED', label: t('subscriptions.statuses.PAUSED')},
                        {value: 'CANCELLED', label: t('subscriptions.statuses.CANCELLED')},
                    ]}
                    value={statusFilter}
                    onChange={setStatusFilter}
                    style={{width: 180}}
                />
                <Select
                    placeholder={t('subscriptions.filterCurrency')}
                    clearable
                    data={['USD', 'EUR', 'RUB']}
                    value={currencyFilter}
                    onChange={setCurrencyFilter}
                    style={{width: 180}}
                />
            </Group>

            <Paper shadow="sm" p="md" radius="md" withBorder>
                <SubscriptionTable
                    subscriptions={filteredSubs}
                    onDelete={handleDelete}
                    onTogglePause={handleTogglePause}
                />
            </Paper>

            <SubscriptionForm
                opened={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                onSubmit={handleAddSubscription}
            />
        </Container>
    );
}