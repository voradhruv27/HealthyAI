// Simple test to verify React components work
import React from 'react';
import { render } from 'react-dom';
import App from './App';

// Test if basic components can render without errors
export const testComponents = () => {
  const testDiv = document.createElement('div');
  try {
    render(<App />, testDiv);
    return { success: true, message: 'All React components render successfully!' };
  } catch (error) {
    return { success: false, message: `Component error: ${error.message}` };
  }
};