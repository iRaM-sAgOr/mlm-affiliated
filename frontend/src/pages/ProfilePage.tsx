import React from 'react';
import { Typography, Box } from '@mui/material';

const ProfilePage: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Profile
      </Typography>
      <Typography>
        Manage your account settings and profile information.
      </Typography>
    </Box>
  );
};

export default ProfilePage;