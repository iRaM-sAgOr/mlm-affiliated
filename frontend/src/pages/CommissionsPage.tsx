import React from 'react';
import { Typography, Box } from '@mui/material';

const CommissionsPage: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Commissions
      </Typography>
      <Typography>
        Track your direct sales and override commission earnings.
      </Typography>
    </Box>
  );
};

export default CommissionsPage;