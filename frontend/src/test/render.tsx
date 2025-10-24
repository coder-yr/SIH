import React from 'react'
import { render, RenderOptions } from '@testing-library/react'
import { Provider } from 'react-redux'
import { BrowserRouter } from 'react-router-dom'
import { ThemeProvider } from '@mui/material'
import { I18nextProvider } from 'react-i18next'
import { store } from '../store/store'
import { theme } from '../theme'
import i18n from './i18n.mock'

const TestWrapper = ({ children }: { children: React.ReactNode }) => {
  return (
    <Provider store={store}>
      <BrowserRouter>
        <ThemeProvider theme={theme}>
          <I18nextProvider i18n={i18n}>
            {children}
          </I18nextProvider>
        </ThemeProvider>
      </BrowserRouter>
    </Provider>
  )
}

const renderWithWrapper = (
  ui: React.ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>
) => render(ui, { wrapper: TestWrapper as React.ComponentType, ...options })

export * from '@testing-library/react'
export { renderWithWrapper as render }