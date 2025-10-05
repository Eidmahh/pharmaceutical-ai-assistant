import React, { useState } from 'react';
import styled from 'styled-components';
import { Search, Menu, X, Globe, FileText, Phone } from 'lucide-react';

const HeaderContainer = styled.header`
  background: white;
  border-bottom: 1px solid #e5e7eb;
  position: sticky;
  top: 0;
  z-index: 1000;
`;

const TopBar = styled.div`
  background: #f8f9fa;
  padding: 8px 0;
  font-size: 14px;
  color: #6b7280;
`;

const TopBarContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
`;

const StockInfo = styled.div`
  display: flex;
  align-items: center;
  gap: 20px;
`;

const TopBarLinks = styled.div`
  display: flex;
  align-items: center;
  gap: 20px;
`;

const TopBarLink = styled.a`
  color: #6b7280;
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 5px;
  
  &:hover {
    color: #ff4757;
  }
`;

const MainHeader = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 80px;
`;

const Logo = styled.div`
  display: flex;
  align-items: center;
  gap: 10px;
`;

const LogoText = styled.h1`
  font-size: 32px;
  font-weight: bold;
  color: #ff4757;
  margin: 0;
`;

const LogoDot = styled.span`
  color: #ff4757;
  font-size: 32px;
`;

const Navigation = styled.nav`
  display: flex;
  align-items: center;
  gap: 40px;
  
  @media (max-width: 768px) {
    display: none;
  }
`;

const NavItem = styled.a`
  color: #374151;
  text-decoration: none;
  font-weight: 500;
  position: relative;
  padding: 10px 0;
  
  &:hover {
    color: #ff4757;
  }
  
  &.active {
    color: #ff4757;
    
    &::after {
      content: '';
      position: absolute;
      bottom: -20px;
      left: 0;
      right: 0;
      height: 3px;
      background: #ff4757;
    }
  }
`;

const RightSection = styled.div`
  display: flex;
  align-items: center;
  gap: 20px;
`;

const SearchButton = styled.button`
  background: none;
  border: none;
  color: #6b7280;
  cursor: pointer;
  padding: 8px;
  
  &:hover {
    color: #ff4757;
  }
`;

const LanguageSelector = styled.select`
  background: none;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  padding: 8px 12px;
  color: #374151;
  cursor: pointer;
  
  &:hover {
    border-color: #ff4757;
  }
`;

const MobileMenuButton = styled.button`
  display: none;
  background: none;
  border: none;
  color: #374151;
  cursor: pointer;
  padding: 8px;
  
  @media (max-width: 768px) {
    display: block;
  }
`;

const MobileMenu = styled.div<{ isOpen: boolean }>`
  display: ${props => props.isOpen ? 'block' : 'none'};
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #e5e7eb;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  
  @media (min-width: 769px) {
    display: none;
  }
`;

const MobileNavItem = styled.a`
  display: block;
  padding: 15px 20px;
  color: #374151;
  text-decoration: none;
  border-bottom: 1px solid #f3f4f6;
  
  &:hover {
    background: #f9fafb;
    color: #ff4757;
  }
`;

interface HeaderProps {
  onSearchClick?: () => void;
}

const Header: React.FC<HeaderProps> = ({ onSearchClick }) => {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  return (
    <HeaderContainer>
      <TopBar>
        <TopBarContent>
          <StockInfo>
            <span>LSE 1,655.00 GBp</span>
          </StockInfo>
          <TopBarLinks>
            <TopBarLink href="#" target="_blank">
              <FileText size={16} />
              Document hub
            </TopBarLink>
            <TopBarLink href="#" target="_blank">
              <Globe size={16} />
              Country sites
            </TopBarLink>
            <TopBarLink href="#" target="_blank">
              <Phone size={16} />
              Contact Us
            </TopBarLink>
          </TopBarLinks>
        </TopBarContent>
      </TopBar>
      
      <MainHeader>
        <Logo>
          <LogoText>hikma<LogoDot>.</LogoDot></LogoText>
        </Logo>
        
        <Navigation>
          <NavItem href="#" className="active">Who we are</NavItem>
          <NavItem href="#">What we do</NavItem>
          <NavItem href="#">Responsibility</NavItem>
          <NavItem href="#">Investors</NavItem>
          <NavItem href="#">Careers</NavItem>
          <NavItem href="#">News</NavItem>
        </Navigation>
        
        <RightSection>
          <SearchButton onClick={onSearchClick}>
            <Search size={20} />
          </SearchButton>
          
          <LanguageSelector>
            <option value="en">English</option>
            <option value="ar">العربية</option>
          </LanguageSelector>
          
          <MobileMenuButton onClick={toggleMobileMenu}>
            {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </MobileMenuButton>
        </RightSection>
      </MainHeader>
      
      <MobileMenu isOpen={isMobileMenuOpen}>
        <MobileNavItem href="#">Who we are</MobileNavItem>
        <MobileNavItem href="#">What we do</MobileNavItem>
        <MobileNavItem href="#">Responsibility</MobileNavItem>
        <MobileNavItem href="#">Investors</MobileNavItem>
        <MobileNavItem href="#">Careers</MobileNavItem>
        <MobileNavItem href="#">News</MobileNavItem>
      </MobileMenu>
    </HeaderContainer>
  );
};

export default Header;
