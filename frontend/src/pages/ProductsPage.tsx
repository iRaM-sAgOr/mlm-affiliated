import React from 'react';
import { Typography, Box } from '@mui/material';

const ProductsPage: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Products
      </Typography>
      <Typography>
        Browse and promote available products. Earn commissions on every sale!
      </Typography>
    </Box>
  );
};

export default ProductsPage;