import React from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  List,
  ListItem,
  ListItemText,
  Stack,
  Chip,
  LinearProgress,
} from '@mui/material';
import { useQuery } from 'react-query';
import { useAuth } from '../hooks/useAuth';
import { dashboardService } from '../services/dashboardService';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet';
import GroupsIcon from '@mui/icons-material/Groups';
import InventoryIcon from '@mui/icons-material/Inventory';
import { Commission } from '../types';

const StatCard: React.FC<{
  title: string;
  value: string;
  icon: React.ReactNode;
  color: string;
}> = ({ title, value, icon, color }) => (
  <Card
    sx={{
      background: `linear-gradient(135deg, ${color}22 0%, ${color}11 100%)`,
      border: `1px solid ${color}33`,
      transition: 'all 0.3s ease',
      '&:hover': {
        transform: 'translateY(-4px)',
        border: `1px solid ${color}66`,
        boxShadow: `0 12px 24px ${color}22`,
      },
    }}
  >
    <CardContent>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="caption" sx={{ opacity: 0.7, fontWeight: 600 }}>
            {title}
          </Typography>
          <Typography variant="h4" sx={{ mt: 1, fontWeight: 700 }}>
            {value}
          </Typography>
        </Box>
        <Box sx={{ p: 1.5, background: `${color}22`, borderRadius: 2, display: 'flex' }}>
          {icon}
        </Box>
      </Box>
    </CardContent>
  </Card>
);

const DashboardPage: React.FC = () => {
  const { user } = useAuth();

  const { data: stats } = useQuery('userStats', dashboardService.getUserStats);
  const { data: recentCommissions } = useQuery('recentCommissions', dashboardService.getRecentCommissions);

  if (!user) return null;

  const availableBalance =
    (stats?.total_selling_income || 0) + (stats?.total_override_income || 0) - (stats?.total_paid_out || 0);
  const totalEarnings = (stats?.total_selling_income || 0) + (stats?.total_override_income || 0);

  return (
    <Box sx={{ pb: 4 }}>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
          Welcome back, {user.full_name || user.email}!
        </Typography>
        <Typography variant="body1" sx={{ opacity: 0.7 }}>
          Here's your affiliate network overview
        </Typography>
      </Box>

      {/* Key Stats Grid */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Available Balance"
            value={`$${availableBalance.toFixed(2)}`}
            icon={<AccountBalanceWalletIcon sx={{ fontSize: 28, color: '#7c3aed' }} />}
            color="#7c3aed"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Earnings"
            value={`$${totalEarnings.toFixed(2)}`}
            icon={<TrendingUpIcon sx={{ fontSize: 28, color: '#0ea5e9' }} />}
            color="#0ea5e9"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Paid Out"
            value={`$${(stats?.total_paid_out || 0).toFixed(2)}`}
            icon={<GroupsIcon sx={{ fontSize: 28, color: '#22c55e' }} />}
            color="#22c55e"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Team Size"
            value={`${stats?.team_size || 0}`}
            icon={<InventoryIcon sx={{ fontSize: 28, color: '#f59e0b' }} />}
            color="#f59e0b"
          />
        </Grid>
      </Grid>

      {/* Income Breakdown & Recent Activity */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card
            sx={{
              border: '1px solid rgba(255,255,255,0.08)',
              backdropFilter: 'blur(6px)',
            }}
          >
            <CardContent>
              <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>
                Income Breakdown
              </Typography>
              <Stack spacing={2.5}>
                <Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.8 }}>
                    <Typography variant="body2">Direct Sales</Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      ${(stats?.total_selling_income || 0).toFixed(2)}
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={totalEarnings > 0 ? ((stats?.total_selling_income || 0) / totalEarnings) * 100 : 0}
                    sx={{ height: 6, borderRadius: 3, background: 'rgba(124,58,237,0.1)' }}
                  />
                </Box>
                <Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.8 }}>
                    <Typography variant="body2">Overrides</Typography>
                    <Typography variant="body2" sx={{ fontWeight: 600 }}>
                      ${(stats?.total_override_income || 0).toFixed(2)}
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={totalEarnings > 0 ? ((stats?.total_override_income || 0) / totalEarnings) * 100 : 0}
                    sx={{ height: 6, borderRadius: 3, background: 'rgba(14,165,233,0.1)' }}
                  />
                </Box>
              </Stack>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card
            sx={{
              border: '1px solid rgba(255,255,255,0.08)',
              backdropFilter: 'blur(6px)',
            }}
          >
            <CardContent>
              <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>
                Your Referral Code
              </Typography>
              <Paper
                sx={{
                  p: 2,
                  background: 'linear-gradient(135deg, rgba(124,58,237,0.1) 0%, rgba(14,165,233,0.1) 100%)',
                  border: '1px solid rgba(124,58,237,0.3)',
                  borderRadius: 2,
                  textAlign: 'center',
                  mb: 2,
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                  '&:hover': { borderColor: 'rgba(124,58,237,0.6)' },
                }}
              >
                <Typography variant="caption" sx={{ opacity: 0.7 }}>
                  Your unique code
                </Typography>
                <Typography variant="h5" sx={{ fontFamily: 'monospace', fontWeight: 700, mt: 0.5 }}>
                  {user.referral_code || 'Loading...'}
                </Typography>
              </Paper>
              <Typography variant="caption" sx={{ opacity: 0.7 }}>
                Share this code with others to earn commissions
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Commissions */}
      {recentCommissions && recentCommissions.length > 0 && (
        <Card
          sx={{
            mt: 3,
            border: '1px solid rgba(255,255,255,0.08)',
            backdropFilter: 'blur(6px)',
          }}
        >
          <CardContent>
            <Typography variant="h6" sx={{ fontWeight: 700, mb: 2 }}>
              Recent Commissions
            </Typography>
            <List>
              {recentCommissions.slice(0, 5).map((commission: Commission, idx: number) => (
                <ListItem key={idx} sx={{ opacity: 0.9 }}>
                  <ListItemText
                    primary={`Sale: $${commission.amount?.toFixed(2) || 'N/A'}`}
                    secondary={`Commission: $${commission.amount?.toFixed(2) || 'N/A'} • ${new Date(commission.created_at || '').toLocaleDateString()}`}
                  />
                  <Chip
                    label={commission.level ? `Level ${commission.level}` : 'Direct'}
                    size="small"
                    color={commission.level ? 'secondary' : 'primary'}
                  />
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      )}
    </Box>
  );
};

export default DashboardPage;