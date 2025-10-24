import React from 'react'
import { Box, Typography, Card, CardContent } from '@mui/material'
import { useTranslation } from 'react-i18next'

const Settings = () => {
  const { t } = useTranslation()

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" component="h1" gutterBottom>
        {t('navigation.settings')}
      </Typography>
      
      <Card>
        <CardContent>
          <Typography variant="body1" color="text.secondary">
            Application settings will be available here.
          </Typography>
        </CardContent>
      </Card>
    </Box>
  )
}

export default Settings