import React from 'react'
import { AppBar, Toolbar, Typography, IconButton, Button, Box } from '@mui/material'
import { Menu as MenuIcon, AccountCircle, Language, ExitToApp } from '@mui/icons-material'
import { useTranslation } from 'react-i18next'
import { useDispatch, useSelector } from 'react-redux'
import { toggleSidebar, setLanguage } from '../store/uiSlice'
import { logout } from '../store/authSlice'
import MLStatusBadge from './MLStatusBadge'

const Navbar = () => {
  const { t, i18n } = useTranslation()
  const dispatch = useDispatch()
  const { user } = useSelector((state: any) => state.auth)
  const { language } = useSelector((state: any) => state.ui)

  const handleLanguageChange = () => {
    const languages = ['en', 'hi', 'as']
    const currentIndex = languages.indexOf(language)
    const nextLanguage = languages[(currentIndex + 1) % languages.length]
    dispatch(setLanguage(nextLanguage))
    i18n.changeLanguage(nextLanguage)
  }

  const handleLogout = () => {
    dispatch(logout())
  }

  const handleMenuClick = () => {
    dispatch(toggleSidebar())
  }

  return (
    <AppBar 
      position="fixed" 
      sx={{ 
        zIndex: (theme: any) => theme.zIndex.drawer + 1,
        height: { xs: '64px', sm: '68px' },
        backgroundColor: 'primary.main',
        boxShadow: 2
      }}
    >
      <Toolbar sx={{ minHeight: { xs: '64px', sm: '68px' } }}>
        <IconButton
          color="inherit"
          aria-label="open drawer"
          onClick={handleMenuClick}
          edge="start"
          sx={{ mr: 2 }}
        >
          <MenuIcon />
        </IconButton>
        
        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          {t('app.title')}
        </Typography>

        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <MLStatusBadge />
          <IconButton color="inherit" onClick={handleLanguageChange}>
            <Language />
          </IconButton>

          {user && (
            <>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mr: 2 }}>
                <AccountCircle />
                <Typography variant="body2">
                  {user.full_name}
                </Typography>
              </Box>

              <Button
                color="inherit"
                onClick={handleLogout}
                startIcon={<ExitToApp />}
              >
                {t('navigation.logout')}
              </Button>
            </>
          )}
        </Box>
      </Toolbar>
    </AppBar>
  )
}

export default Navbar