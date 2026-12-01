import { Table, Badge, Text, ActionIcon, Menu } from '@mantine/core';
import { Subscription } from '../api/types';
import { IconDotsVertical, IconTrash, IconPlayerPause, IconPlayerPlay } from '@tabler/icons-react';

interface Props {
  subscriptions: Subscription[];
  onDelete: (id: string) => void;
  onTogglePause: (id: string, currentStatus: string) => void;
}

const getStatusColor = (status: string) => {
  switch (status) {
    case 'ACTIVE': return 'green';
    case 'PAUSED': return 'yellow';
    case 'CANCELLED': return 'red';
    default: return 'gray';
  }
};

export function SubscriptionTable({ subscriptions, onDelete, onTogglePause }: Props) {
  const rows = subscriptions.map((sub) => (
    <Table.Tr key={sub.id}>
      <Table.Td>{sub.name}</Table.Td>
      <Table.Td>{sub.cost} {sub.currency}</Table.Td>
      <Table.Td>{sub.periodicity}</Table.Td>
      <Table.Td>{new Date(sub.next_charge_date).toLocaleDateString()}</Table.Td>
      <Table.Td>
        <Badge color={getStatusColor(sub.status)}>
          {sub.status}
        </Badge>
      </Table.Td>
      <Table.Td>
        <Menu shadow="md" width={200}>
          <Menu.Target>
            <ActionIcon variant="subtle" color="gray">
              <IconDotsVertical size={16} />
            </ActionIcon>
          </Menu.Target>
          <Menu.Dropdown>
            <Menu.Item>Edit</Menu.Item>
            
            <Menu.Item 
              leftSection={sub.status === 'PAUSED' ? <IconPlayerPlay size={14} /> : <IconPlayerPause size={14} />}
              onClick={() => onTogglePause(sub.id, sub.status)}
            >
              {sub.status === 'PAUSED' ? 'Resume' : 'Pause'}
            </Menu.Item>

            <Menu.Item 
              color="red" 
              leftSection={<IconTrash size={14} />}
              onClick={() => {
                if (window.confirm(`Are you sure you want to delete ${sub.name}?`)) {
                  onDelete(sub.id);
                }
              }}
            >
              Delete
            </Menu.Item>
          </Menu.Dropdown>
        </Menu>
      </Table.Td>
    </Table.Tr>
  ));

  return (
    <Table striped highlightOnHover withTableBorder>
      <Table.Thead>
        <Table.Tr>
          <Table.Th>Name</Table.Th>
          <Table.Th>Cost</Table.Th>
          <Table.Th>Period</Table.Th>
          <Table.Th>Next Charge</Table.Th>
          <Table.Th>Status</Table.Th>
          <Table.Th>Actions</Table.Th>
        </Table.Tr>
      </Table.Thead>
      <Table.Tbody>
        {rows.length > 0 ? rows : (
          <Table.Tr>
            <Table.Td colSpan={6}>
              <Text ta="center" c="dimmed" py="md">No subscriptions found.</Text>
            </Table.Td>
          </Table.Tr>
        )}
      </Table.Tbody>
    </Table>
  );
}