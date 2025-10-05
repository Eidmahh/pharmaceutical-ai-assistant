import React, { useState } from 'react';
import styled, { createGlobalStyle } from 'styled-components';
import Header from './components/Header';
import Footer from './components/Footer';
import MainContent from './components/MainContent';
import ChatBot from './components/ChatBot';
import axios from 'axios';

const GlobalStyle = createGlobalStyle`
  * {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
  }
  
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
      'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
      sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    line-height: 1.6;
    color: #333;
    background-color: #ffffff;
  }
  
  html {
    scroll-behavior: smooth;
  }
  
  a {
    color: inherit;
    text-decoration: none;
  }
  
  button {
    font-family: inherit;
  }
  
  input, textarea {
    font-family: inherit;
  }
`;

const AppContainer = styled.div`
  min-height: 100vh;
  display: flex;
  flex-direction: column;
`;

const MainWrapper = styled.main`
  flex: 1;
`;

// API configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [isSearchOpen, setIsSearchOpen] = useState(false);

  const handleSendMessage = async (message: string): Promise<string> => {
    try {
      const response = await axios.post(`${API_BASE_URL}/chat`, {
        message: message,
        conversation_id: localStorage.getItem('conversation_id') || null
      }, {
        headers: {
          'Content-Type': 'application/json',
        },
        timeout: 30000, // 30 second timeout
      });

      // Type assertion for response data
      const responseData = response.data as any;

      // Store conversation ID for future requests
      if (responseData.conversation_id) {
        localStorage.setItem('conversation_id', responseData.conversation_id);
      }

      return responseData.answer || responseData.response || 'I apologize, but I received an unexpected response format.';
    } catch (error) {
      console.error('Error sending message to chatbot:', error);
      
      // Type guard for axios error
      if (error && typeof error === 'object' && 'isAxiosError' in error) {
        const axiosError = error as any;
        if (axiosError.code === 'ECONNABORTED') {
          return 'The request timed out. Please try again with a shorter message.';
        }
        if (axiosError.response?.status === 404) {
          return 'The chatbot service is currently unavailable. Please try again later.';
        }
        if (axiosError.response?.status >= 500) {
          return 'There was a server error. Please try again later.';
        }
      }
      
      return 'I apologize, but I\'m having trouble connecting to the server right now. Please check your internet connection and try again.';
    }
  };

  const handleSearchClick = () => {
    setIsSearchOpen(!isSearchOpen);
  };

  return (
    <AppContainer>
      <GlobalStyle />
      <Header onSearchClick={handleSearchClick} />
      <MainWrapper>
        <MainContent />
      </MainWrapper>
      <Footer />
      <ChatBot onSendMessage={handleSendMessage} />
    </AppContainer>
  );
}

export default App;
