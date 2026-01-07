import React from 'react';
import { Typography, Box } from '@mui/material';

const PayoutsPage: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Payouts
      </Typography>
      <Typography>
        Request and track your commission payouts.
      </Typography>
    </Box>
  );
};

export default PayoutsPage;