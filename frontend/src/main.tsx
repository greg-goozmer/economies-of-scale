import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter, HashRouter } from 'react-router-dom';
import { COSTS_DEMO } from './costsEnvironment';
import 'bootstrap/dist/css/bootstrap.min.css';
import './costs.css';
import App from './App';
import { Provider } from 'react-redux';
import { costsStore } from './store/costsStore';

const Router = COSTS_DEMO ? HashRouter : BrowserRouter;
ReactDOM.createRoot(document.getElementById('root')!).render(<React.StrictMode><Provider store={costsStore}><Router><App /></Router></Provider></React.StrictMode>);

if (import.meta.env.PROD && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register(`${import.meta.env.BASE_URL}costs-sw.js`, { scope: import.meta.env.BASE_URL })
      .catch(error => console.error('Не удалось включить автономный режим', error));
  });
}
