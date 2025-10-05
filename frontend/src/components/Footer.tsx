import React from 'react';
import styled from 'styled-components';
import { Mail, Facebook, Twitter, Youtube, Linkedin, Instagram, ArrowRight } from 'lucide-react';

const FooterContainer = styled.footer`
  background: #ff4757;
  color: white;
  padding: 60px 0 20px;
`;

const FooterContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
`;

const FooterGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 40px;
  margin-bottom: 40px;
`;

const FooterSection = styled.div`
  h3 {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 20px;
    color: white;
  }
`;

const FooterLinks = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
`;

const FooterLink = styled.li`
  margin-bottom: 12px;
  
  a {
    color: rgba(255, 255, 255, 0.9);
    text-decoration: none;
    font-size: 14px;
    transition: color 0.2s;
    
    &:hover {
      color: white;
    }
  }
`;

const NewsletterSection = styled.div`
  background: rgba(255, 255, 255, 0.1);
  padding: 30px;
  border-radius: 8px;
  margin-bottom: 40px;
`;

const NewsletterContent = styled.div`
  display: flex;
  align-items: center;
  gap: 20px;
  
  @media (max-width: 768px) {
    flex-direction: column;
    text-align: center;
  }
`;

const NewsletterIcon = styled.div`
  background: rgba(255, 255, 255, 0.2);
  padding: 15px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
`;

const NewsletterText = styled.div`
  flex: 1;
  
  h3 {
    margin: 0 0 5px 0;
    font-size: 18px;
    font-weight: 600;
  }
  
  p {
    margin: 0;
    font-size: 14px;
    opacity: 0.9;
  }
`;

const NewsletterButton = styled.button`
  background: transparent;
  border: 2px solid white;
  color: white;
  padding: 12px 24px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
  
  &:hover {
    background: white;
    color: #ff4757;
  }
`;

const SocialSection = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 40px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  
  @media (max-width: 768px) {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
`;

const SocialLinks = styled.div`
  display: flex;
  gap: 15px;
`;

const SocialLink = styled.a`
  color: rgba(255, 255, 255, 0.8);
  transition: color 0.2s;
  
  &:hover {
    color: white;
  }
`;

const Copyright = styled.div`
  font-size: 14px;
  opacity: 0.8;
`;

const HikmaLogo = styled.div`
  position: absolute;
  right: 40px;
  bottom: 40px;
  font-size: 120px;
  font-weight: bold;
  color: rgba(255, 255, 255, 0.1);
  transform: rotate(-90deg);
  transform-origin: center;
  pointer-events: none;
  
  @media (max-width: 768px) {
    display: none;
  }
`;

const Footer: React.FC = () => {
  return (
    <FooterContainer>
      <FooterContent>
        <FooterGrid>
          <FooterSection>
            <h3>Navigation</h3>
            <FooterLinks>
              <FooterLink><a href="#">Who we are</a></FooterLink>
              <FooterLink><a href="#">What we do</a></FooterLink>
              <FooterLink><a href="#">Responsibility</a></FooterLink>
              <FooterLink><a href="#">Investors</a></FooterLink>
              <FooterLink><a href="#">Careers</a></FooterLink>
              <FooterLink><a href="#">News</a></FooterLink>
            </FooterLinks>
          </FooterSection>
          
          <FooterSection>
            <h3>Site tools</h3>
            <FooterLinks>
              <FooterLink><a href="#">Contact</a></FooterLink>
              <FooterLink><a href="#">Investors</a></FooterLink>
              <FooterLink><a href="#">Newsletter</a></FooterLink>
              <FooterLink><a href="#">Sitemap</a></FooterLink>
              <FooterLink><a href="#">Search</a></FooterLink>
              <FooterLink><a href="#">Cookie settings</a></FooterLink>
            </FooterLinks>
          </FooterSection>
          
          <FooterSection>
            <h3>Legal</h3>
            <FooterLinks>
              <FooterLink><a href="#">Cookie policy</a></FooterLink>
              <FooterLink><a href="#">Code of Conduct</a></FooterLink>
              <FooterLink><a href="#">Community guidelines</a></FooterLink>
              <FooterLink><a href="#">Disclaimer</a></FooterLink>
              <FooterLink><a href="#">Modern Slavery Act statement</a></FooterLink>
              <FooterLink><a href="#">Privacy policy</a></FooterLink>
              <FooterLink><a href="#">Terms of use</a></FooterLink>
            </FooterLinks>
          </FooterSection>
          
          <FooterSection>
            <h3>Contact us</h3>
            <FooterLinks>
              <FooterLink><a href="#">Report a possible adverse event</a></FooterLink>
              <FooterLink><a href="#">Speak Up line</a></FooterLink>
            </FooterLinks>
          </FooterSection>
        </FooterGrid>
        
        <NewsletterSection>
          <NewsletterContent>
            <NewsletterIcon>
              <Mail size={24} />
            </NewsletterIcon>
            <NewsletterText>
              <h3>Stay informed</h3>
              <p>Subscribe to our newsletter</p>
            </NewsletterText>
            <NewsletterButton>
              Stay informed
              <ArrowRight size={16} />
            </NewsletterButton>
          </NewsletterContent>
        </NewsletterSection>
        
        <SocialSection>
          <SocialLinks>
            <SocialLink href="#" target="_blank">
              <Facebook size={20} />
            </SocialLink>
            <SocialLink href="#" target="_blank">
              <Twitter size={20} />
            </SocialLink>
            <SocialLink href="#" target="_blank">
              <Youtube size={20} />
            </SocialLink>
            <SocialLink href="#" target="_blank">
              <Linkedin size={20} />
            </SocialLink>
            <SocialLink href="#" target="_blank">
              <Instagram size={20} />
            </SocialLink>
          </SocialLinks>
          
          <Copyright>
            © Hikma Pharmaceuticals PLC 2025
          </Copyright>
        </SocialSection>
      </FooterContent>
      
      <HikmaLogo>
        hikma
      </HikmaLogo>
    </FooterContainer>
  );
};

export default Footer;
