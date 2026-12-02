import { useState } from 'react';
import { Container, Title, Paper, Group, Button, Grid, Text } from '@mantine/core';
import { DatePickerInput } from '@mantine/dates';
import { IconDownload, IconFileSpreadsheet, IconCalendar } from '@tabler/icons-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import Papa from 'papaparse';
import { useTranslation } from 'react-i18next';
import { mockCategoryData, mockMonthlyData } from '../mocks/reports';
import '@mantine/dates/styles.css';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

export default function Reports() {
  const { t } = useTranslation();
  const [dateRange, setDateRange] = useState<[Date | null, Date | null]>([null, null]);

  const [tableData] = useState([
    { Name: 'Netflix', Category: 'Entertainment', Cost: '15.99', Date: '2026-12-15' },
    { Name: 'GitHub Copilot', Category: 'Work', Cost: '100.00', Date: '2027-01-10' },
    { Name: 'Spotify', Category: 'Entertainment', Cost: '9.99', Date: '2026-12-20' },
  ]);

  const exportToCSV = () => {
    const csv = Papa.unparse(tableData);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', 'subscription_report.csv');
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const exportToXLSX = () => {
    alert("XLSX export functionality will be connected to the backend later.");
  };

  return (
    <Container size="lg" py="xl">
      <Group justify="space-between" mb="lg">
        <Title order={2}>{t('reports.title')}</Title>
        <Group>
          <Button leftSection={<IconDownload size={16} />} variant="outline" onClick={exportToCSV}>
            {t('reports.exportCsv')}
          </Button>
          <Button leftSection={<IconFileSpreadsheet size={16} />} variant="outline" color="green" onClick={exportToXLSX}>
            {t('reports.exportXlsx')}
          </Button>
        </Group>
      </Group>

      <Paper shadow="sm" p="md" radius="md" withBorder mb="lg">
        <Group align="flex-end">
          <DatePickerInput
            type="range"
            label={t('reports.periodLabel')}
            placeholder={t('reports.periodPlaceholder')}
            value={dateRange}
            onChange={setDateRange}
            leftSection={<IconCalendar size={16} />}
            clearable
            style={{ flex: 1, maxWidth: 400 }}
          />
          <Button variant="filled" color="blue">{t('reports.applyFilter')}</Button>
        </Group>
      </Paper>

      <Grid>
        <Grid.Col span={{ base: 12, md: 6 }}>
          <Paper shadow="sm" p="md" radius="md" withBorder h="400px">
            <Text fw={500} mb="md">{t('reports.expensesByCategory')}</Text>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={mockCategoryData}
                  dataKey="amount"
                  nameKey="category"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  fill="#8884d8"
                  label
                >
                  {mockCategoryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `$${Number(value).toFixed(2)}`} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </Paper>
        </Grid.Col>

        <Grid.Col span={{ base: 12, md: 6 }}>
          <Paper shadow="sm" p="md" radius="md" withBorder h="400px">
            <Text fw={500} mb="md">{t('reports.monthlyDynamics')}</Text>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mockMonthlyData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip formatter={(value) => `$${Number(value).toFixed(2)}`} />
                <Bar dataKey="amount" fill="#0088FE" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid.Col>
      </Grid>
    </Container>
  );
}