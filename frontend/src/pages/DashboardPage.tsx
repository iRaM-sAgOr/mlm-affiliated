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
} from '@mui/material';
import { useQuery } from 'react-query';
import { useAuth } from '../hooks/useAuth';
import { dashboardService } from '../services/dashboardService';
import { PieChart } from '@mui/x-charts/PieChart';
import { Commission } from '../types';

const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  
  const { data: stats } = useQuery('userStats', dashboardService.getUserStats);
  const { data: recentCommissions } = useQuery('recentCommissions', dashboardService.getRecentCommissions);

  if (!user) return null;

  const availableBalance = (stats?.total_selling_income || 0) + 
                          (stats?.total_override_income || 0) - 
                          (stats?.total_paid_out || 0);

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Welcome back, {user.full_name || user.email}!
      </Typography>
      
      <Grid container spacing={3} sx={{ mt: 2 }}>
        {/* Stats Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Available Balance
              </Typography>
              <Typography variant="h5">
                ${availableBalance.toFixed(2)}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Sales
              </Typography>
              <Typography variant="h5">
                {stats?.total_sales || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Team Size
              </Typography>
              <Typography variant="h5">
                {stats?.team_size || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Referral Code
              </Typography>
              <Typography variant="h6" sx={{ fontFamily: 'monospace' }}>
                {user.referral_code}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        
        {/* Earnings Breakdown */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Earnings Breakdown
            </Typography>
            <PieChart
              series={[
                {
                  data: [
                    {
                      id: 0,
                      value: stats?.total_selling_income || 0,
                      label: 'Direct Sales',
                    },
                    {
                      id: 1,
                      value: stats?.total_override_income || 0,
                      label: 'Override Commissions',
                    },
                  ],
                },
              ]}
              width={400}
              height={200}
            />
          </Paper>
        </Grid>
        
        {/* Recent Activity */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Recent Commissions
            </Typography>
            <List>
              {recentCommissions?.slice(0, 5).map((commission: Commission) => (
                <ListItem key={commission.id}>
                  <ListItemText
                    primary={`${commission.commission_type}: $${commission.amount}`}
                    secondary={new Date(commission.created_at).toLocaleDateString()}
                  />
                </ListItem>
              )) || (
                <ListItem>
                  <ListItemText primary="No recent commissions" />
                </ListItem>
              )}
            </List>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default DashboardPage;