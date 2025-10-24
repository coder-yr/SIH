import React, { useEffect, useState } from 'react';
import { Chip, Tooltip, CircularProgress } from '@mui/material';
import { Psychology as AIIcon, CheckCircle, Error } from '@mui/icons-material';
import { mlService, MLStatusResponse } from '../services/ml.service';

const MLStatusBadge: React.FC = () => {
  const [status, setStatus] = useState<MLStatusResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkMLStatus = async () => {
      try {
        const result = await mlService.getMLStatus();
        setStatus(result);
      } catch (error) {
        console.error('Failed to check ML status:', error);
      } finally {
        setLoading(false);
      }
    };

    checkMLStatus();
  }, []);

  if (loading) {
    return (
      <Chip
        icon={<CircularProgress size={16} />}
        label="Checking ML..."
        size="small"
        variant="outlined"
      />
    );
  }

  if (!status) {
    return null;
  }

  const isAvailable = status.status === 'available';
  const icon = isAvailable ? <CheckCircle /> : <Error />;
  const color = isAvailable ? 'success' : 'warning';
  const label = isAvailable ? 'ML Active' : 'ML Unavailable';

  return (
    <Tooltip title={status.message}>
      <Chip
        icon={icon}
        label={label}
        color={color}
        size="small"
        sx={{ ml: 1 }}
      />
    </Tooltip>
  );
};

export default MLStatusBadge;
