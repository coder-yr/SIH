import React from 'react'
import { render } from '@testing-library/react'
import { Provider } from 'react-redux'
import { BrowserRouter } from 'react-router-dom'
import { ThemeProvider } from '@mui/material'
import { I18nextProvider } from 'react-i18next'
import { store } from '../store/store'
import { theme } from '../theme'
import i18n from './i18n.mock'

export const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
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

export function renderWithProviders(ui: React.ReactElement) {
  return render(ui, { wrapper: AllTheProviders as React.ComponentType })
}

export function renderWithProviders(
  ui: React.ReactElement,
  {
    preloadedState = {},
    ...renderOptions
  } = {}
) {
  function Wrapper({ children }: { children: React.ReactNode }) {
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

  return {
    store,
    ...render(ui, {
      wrapper: Wrapper as React.ComponentType,
      ...renderOptions,
    }),
  }
}