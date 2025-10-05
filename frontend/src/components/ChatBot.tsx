import React, { useState, useRef, useEffect } from 'react';
import styled from 'styled-components';
import { Send, Bot, User, Minimize2, Maximize2, X, MessageCircle, Languages, Paperclip, MoreHorizontal } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const ChatContainer = styled(motion.div)<{ isMinimized: boolean; isFullScreen: boolean }>`
  position: fixed;
  right: 20px;
  bottom: 20px;
  width: ${props => props.isFullScreen ? '100vw' : props.isMinimized ? '60px' : '400px'};
  height: ${props => props.isFullScreen ? '100vh' : props.isMinimized ? '60px' : '600px'};
  background: white;
  border-radius: ${props => props.isFullScreen ? '0' : '16px'};
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  z-index: 1000;
  border: 1px solid #e5e7eb;
  
  ${props => props.isFullScreen && `
    right: 0;
    bottom: 0;
    border-radius: 0;
  `}
`;

const ChatHeader = styled.div<{ isMinimized: boolean }>`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: ${props => props.isMinimized ? '18px' : '20px'};
  border-radius: ${props => props.isMinimized ? '50%' : '16px 16px 0 0'};
  display: flex;
  align-items: center;
  justify-content: ${props => props.isMinimized ? 'center' : 'space-between'};
  cursor: ${props => props.isMinimized ? 'pointer' : 'default'};
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, rgba(255,255,255,0.1) 0%, transparent 100%);
  }
`;

const ChatHeaderLeft = styled.div`
  display: flex;
  align-items: center;
  gap: 12px;
  z-index: 1;
`;

const BotAvatar = styled.div`
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
`;

const BotInfo = styled.div`
  h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
  }
  
  p {
    margin: 0;
    font-size: 12px;
    opacity: 0.9;
  }
`;

const ChatControls = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
  z-index: 1;
`;

const ControlButton = styled.button`
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  padding: 8px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
  
  &:hover {
    background: rgba(255, 255, 255, 0.3);
  }
`;

const LanguageToggle = styled.div`
  display: flex;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  padding: 4px;
  gap: 4px;
`;

const LanguageButton = styled.button<{ active: boolean }>`
  background: ${props => props.active ? 'white' : 'transparent'};
  color: ${props => props.active ? '#667eea' : 'white'};
  border: none;
  padding: 6px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
`;

const WelcomeMessage = styled.div`
  padding: 20px;
  text-align: center;
  color: #6b7280;
  
  h4 {
    margin: 0 0 8px 0;
    color: #374151;
    font-size: 18px;
  }
  
  p {
    margin: 0;
    font-size: 14px;
    line-height: 1.5;
  }
`;

const ChatMessages = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  
  &::-webkit-scrollbar {
    width: 6px;
  }
  
  &::-webkit-scrollbar-track {
    background: #f1f5f9;
  }
  
  &::-webkit-scrollbar-thumb {
    background: #cbd5e1;
    border-radius: 3px;
  }
`;

const Message = styled(motion.div)<{ isUser: boolean }>`
  display: flex;
  align-items: flex-start;
  gap: 12px;
  ${props => props.isUser && 'flex-direction: row-reverse;'}
`;

const MessageAvatar = styled.div<{ isUser: boolean }>`
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: ${props => props.isUser ? '#667eea' : '#f3f4f6'};
  color: ${props => props.isUser ? 'white' : '#6b7280'};
`;

const MessageBubble = styled.div<{ isUser: boolean }>`
  max-width: 80%;
  padding: 12px 16px;
  border-radius: 18px;
  background: ${props => props.isUser ? '#667eea' : '#f3f4f6'};
  color: ${props => props.isUser ? 'white' : '#374151'};
  font-size: 14px;
  line-height: 1.5;
  position: relative;
  
  ${props => props.isUser ? `
    border-bottom-right-radius: 6px;
  ` : `
    border-bottom-left-radius: 6px;
  `}
`;

const MessageTime = styled.div<{ isUser: boolean }>`
  font-size: 11px;
  color: #9ca3af;
  margin-top: 4px;
  ${props => props.isUser && 'text-align: right;'}
`;

const TypingIndicator = styled(motion.div)`
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 20px;
`;

const TypingDots = styled.div`
  display: flex;
  gap: 4px;
  
  span {
    width: 8px;
    height: 8px;
    background: #cbd5e1;
    border-radius: 50%;
    animation: typing 1.4s infinite ease-in-out;
    
    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
  }
  
  @keyframes typing {
    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
  }
`;

const ChatInput = styled.div`
  padding: 20px;
  border-top: 1px solid #e5e7eb;
  background: #fafafa;
  border-radius: 0 0 16px 16px;
`;

const InputContainer = styled.div`
  display: flex;
  align-items: flex-end;
  gap: 12px;
  background: white;
  border: 2px solid #e5e7eb;
  border-radius: 24px;
  padding: 8px 16px;
  transition: border-color 0.2s;
  
  &:focus-within {
    border-color: #667eea;
  }
`;

const MessageInput = styled.textarea`
  flex: 1;
  border: none;
  outline: none;
  resize: none;
  font-size: 14px;
  line-height: 1.5;
  padding: 8px 0;
  max-height: 100px;
  background: transparent;
  
  &::placeholder {
    color: #9ca3af;
  }
`;

const InputActions = styled.div`
  display: flex;
  align-items: center;
  gap: 8px;
`;

const ActionButton = styled.button`
  background: none;
  border: none;
  color: #6b7280;
  cursor: pointer;
  padding: 6px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  
  &:hover {
    background: #f3f4f6;
    color: #374151;
  }
`;

const SendButton = styled.button<{ disabled: boolean }>`
  background: ${props => props.disabled ? '#e5e7eb' : '#667eea'};
  color: white;
  border: none;
  padding: 10px;
  border-radius: 50%;
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  
  &:hover:not(:disabled) {
    background: #5a67d8;
    transform: scale(1.05);
  }
`;

const QuickActions = styled.div`
  display: flex;
  gap: 8px;
  margin-top: 12px;
  flex-wrap: wrap;
`;

const QuickActionButton = styled.button`
  background: white;
  border: 1px solid #e5e7eb;
  color: #6b7280;
  padding: 8px 12px;
  border-radius: 16px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
  
  &:hover {
    border-color: #667eea;
    color: #667eea;
  }
`;

interface Message {
  id: string;
  content: string;
  isUser: boolean;
  timestamp: Date;
  confidence?: number;
  sources?: string[];
}

interface ChatBotProps {
  onSendMessage?: (message: string) => Promise<string>;
}

const ChatBot: React.FC<ChatBotProps> = ({ onSendMessage }) => {
  const [isMinimized, setIsMinimized] = useState(true);
  const [isFullScreen, setIsFullScreen] = useState(false);
  const [language, setLanguage] = useState<'en' | 'ar'>('en');
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      isUser: true,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsTyping(true);

    try {
      // Simulate API call or use the provided onSendMessage function
      const response = onSendMessage 
        ? await onSendMessage(inputValue)
        : await simulateResponse(inputValue);

      const botMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: response,
        isUser: false,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: "I apologize, but I'm having trouble processing your request right now. Please try again later.",
        isUser: false,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const simulateResponse = async (message: string): Promise<string> => {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 2000));
    
    // Simple response logic for demo
    if (message.toLowerCase().includes('hello') || message.toLowerCase().includes('hi')) {
      return language === 'ar' 
        ? 'مرحباً! أنا مساعدك الافتراضي في شركة حكمة للأدوية. كيف يمكنني مساعدتك اليوم؟'
        : 'Hello! I\'m your virtual assistant for Hikma Pharmaceuticals. How can I help you today?';
    }
    
    if (message.toLowerCase().includes('product') || message.toLowerCase().includes('medicine')) {
      return 'I can help you with information about Hikma\'s extensive portfolio of over 800+ high-quality medicines, including injectables, generics, and specialty pharmaceuticals. What specific product are you looking for?';
    }
    
    return 'Thank you for your question. I\'m here to help with information about Hikma Pharmaceuticals, our products, and services. Could you please provide more details about what you\'re looking for?';
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const quickActions = language === 'ar' ? [
    'معلومات عن الشركة',
    'المنتجات الطبية',
    'تتبع الشحنة',
    'الاستفسارات الطبية'
  ] : [
    'Company Info',
    'Product Search',
    'Track Shipment',
    'Medical Inquiry'
  ];

  if (isMinimized) {
    return (
      <ChatContainer
        isMinimized={true}
        isFullScreen={false}
        onClick={() => setIsMinimized(false)}
        initial={{ scale: 0 }}
        animate={{ scale: 1 }}
        transition={{ type: "spring", stiffness: 260, damping: 20 }}
      >
        <ChatHeader isMinimized={true}>
          <MessageCircle size={24} />
        </ChatHeader>
      </ChatContainer>
    );
  }

  return (
    <ChatContainer
      isMinimized={false}
      isFullScreen={isFullScreen}
      initial={{ opacity: 0, y: 50 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ type: "spring", stiffness: 260, damping: 20 }}
    >
      <ChatHeader isMinimized={false}>
        <ChatHeaderLeft>
          <BotAvatar>
            <Bot size={18} />
          </BotAvatar>
          <BotInfo>
            <h3>{language === 'ar' ? 'مساعد حكمة' : 'Hikma Assistant'}</h3>
            <p>{language === 'ar' ? 'متصل الآن' : 'Online now'}</p>
          </BotInfo>
        </ChatHeaderLeft>
        
        <ChatControls>
          <LanguageToggle>
            <LanguageButton 
              active={language === 'en'} 
              onClick={() => setLanguage('en')}
            >
              EN
            </LanguageButton>
            <LanguageButton 
              active={language === 'ar'} 
              onClick={() => setLanguage('ar')}
            >
              عربي
            </LanguageButton>
          </LanguageToggle>
          
          <ControlButton onClick={() => setIsFullScreen(!isFullScreen)}>
            {isFullScreen ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
          </ControlButton>
          
          <ControlButton onClick={() => setIsMinimized(true)}>
            <X size={16} />
          </ControlButton>
        </ChatControls>
      </ChatHeader>
      
      {messages.length === 0 && (
        <WelcomeMessage>
          <h4>
            {language === 'ar' 
              ? 'مرحباً بك في مساعد حكمة الذكي' 
              : 'Welcome to Hikma AI Assistant'
            }
          </h4>
          <p>
            {language === 'ar'
              ? 'أنا هنا لمساعدتك في الحصول على معلومات حول منتجات حكمة الطبية والخدمات'
              : 'I\'m here to help you with information about Hikma\'s pharmaceutical products and services'
            }
          </p>
        </WelcomeMessage>
      )}
      
      <ChatMessages>
        <AnimatePresence>
          {messages.map((message) => (
            <Message
              key={message.id}
              isUser={message.isUser}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
            >
              <MessageAvatar isUser={message.isUser}>
                {message.isUser ? <User size={16} /> : <Bot size={16} />}
              </MessageAvatar>
              <div>
                <MessageBubble isUser={message.isUser}>
                  {message.content}
                </MessageBubble>
                <MessageTime isUser={message.isUser}>
                  {message.timestamp.toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </MessageTime>
              </div>
            </Message>
          ))}
        </AnimatePresence>
        
        {isTyping && (
          <TypingIndicator
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <MessageAvatar isUser={false}>
              <Bot size={16} />
            </MessageAvatar>
            <TypingDots>
              <span></span>
              <span></span>
              <span></span>
            </TypingDots>
          </TypingIndicator>
        )}
        
        <div ref={messagesEndRef} />
      </ChatMessages>
      
      <ChatInput>
        <InputContainer>
          <MessageInput
            ref={inputRef}
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={
              language === 'ar' 
                ? 'اكتب رسالتك هنا...' 
                : 'Type your message here...'
            }
            rows={1}
          />
          
          <InputActions>
            <ActionButton>
              <Paperclip size={16} />
            </ActionButton>
            <ActionButton>
              <MoreHorizontal size={16} />
            </ActionButton>
            <SendButton 
              disabled={!inputValue.trim() || isTyping}
              onClick={handleSendMessage}
            >
              <Send size={16} />
            </SendButton>
          </InputActions>
        </InputContainer>
        
        <QuickActions>
          {quickActions.map((action, index) => (
            <QuickActionButton
              key={index}
              onClick={() => setInputValue(action)}
            >
              {action}
            </QuickActionButton>
          ))}
        </QuickActions>
      </ChatInput>
    </ChatContainer>
  );
};

export default ChatBot;
