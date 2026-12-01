import { useState, useMemo } from 'react';
import { Container, Title, Button, Group, Paper, Select, TextInput } from '@mantine/core';
import { IconPlus, IconSearch } from '@tabler/icons-react';
import { SubscriptionTable } from '../components/SubscriptionTable';
import { SubscriptionForm } from '../components/SubscriptionForm';
import { mockSubscriptions } from '../mocks/subscriptions';
import { Subscription } from '../api/types';

export default function Subscriptions() {
  const [subs, setSubs] = useState<Subscription[]>(mockSubscriptions);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Filter states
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
        return { ...sub, status: currentStatus === 'ACTIVE' ? 'PAUSED' : 'ACTIVE' };
      }
      return sub;
    }));
  };

  // Filter logic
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
        <Title order={2}>Subscriptions</Title>
        <Button 
          leftSection={<IconPlus size={16} />} 
          color="blue"
          onClick={() => setIsModalOpen(true)}
        >
          Add Subscription
        </Button>
      </Group>

      <Group mb="md">
        <TextInput
          placeholder="Search by name..."
          leftSection={<IconSearch size={16} />}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.currentTarget.value)}
          style={{ flex: 1 }}
        />
        <Select
          placeholder="Filter by Status"
          clearable
          data={['ACTIVE', 'PAUSED', 'CANCELLED']}
          value={statusFilter}
          onChange={setStatusFilter}
          style={{ width: 180 }}
        />
        <Select
          placeholder="Filter by Currency"
          clearable
          data={['USD', 'EUR', 'RUB']}
          value={currencyFilter}
          onChange={setCurrencyFilter}
          style={{ width: 180 }}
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