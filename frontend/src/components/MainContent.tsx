import React from 'react';
import styled from 'styled-components';
import { ArrowRight, Play, TrendingUp, Users, Award, Globe } from 'lucide-react';
import { motion } from 'framer-motion';

const ContentContainer = styled.main`
  min-height: calc(100vh - 160px);
`;

const HeroSection = styled.section`
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  padding: 80px 0;
  position: relative;
  overflow: hidden;
`;

const HeroContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
    gap: 40px;
    text-align: center;
  }
`;

const HeroText = styled.div`
  h1 {
    font-size: 3.5rem;
    font-weight: 700;
    color: #1a202c;
    line-height: 1.2;
    margin-bottom: 24px;
    
    @media (max-width: 768px) {
      font-size: 2.5rem;
    }
  }
  
  p {
    font-size: 1.25rem;
    color: #4a5568;
    line-height: 1.6;
    margin-bottom: 32px;
  }
`;

const CTAButton = styled(motion.button)`
  background: #ff4757;
  color: white;
  border: none;
  padding: 16px 32px;
  border-radius: 50px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 12px;
  transition: all 0.3s ease;
  
  &:hover {
    background: #ff3742;
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(255, 71, 87, 0.3);
  }
`;

const HeroVisual = styled.div`
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
`;

const HeroImage = styled.div`
  width: 400px;
  height: 300px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
  font-weight: 600;
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M 10 0 L 0 0 0 10" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="1"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
  }
  
  @media (max-width: 768px) {
    width: 300px;
    height: 200px;
  }
`;

const FloatingCard = styled(motion.div)`
  position: absolute;
  background: white;
  padding: 16px;
  border-radius: 12px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
`;

const StatsSection = styled.section`
  padding: 80px 0;
  background: white;
`;

const StatsContainer = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 40px;
  margin-bottom: 60px;
`;

const StatCard = styled(motion.div)`
  text-align: center;
  padding: 40px 20px;
  border-radius: 16px;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  
  .icon {
    width: 60px;
    height: 60px;
    background: #ff4757;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 20px;
    color: white;
  }
  
  h3 {
    font-size: 2.5rem;
    font-weight: 700;
    color: #1a202c;
    margin: 0 0 8px 0;
  }
  
  p {
    color: #4a5568;
    font-size: 16px;
    margin: 0;
  }
`;

const FeaturesSection = styled.section`
  padding: 80px 0;
  background: #f8fafc;
`;

const FeaturesContainer = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  text-align: center;
`;

const SectionTitle = styled.h2`
  font-size: 2.5rem;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 16px;
`;

const SectionSubtitle = styled.p`
  font-size: 1.25rem;
  color: #4a5568;
  margin-bottom: 60px;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
`;

const FeaturesGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 40px;
`;

const FeatureCard = styled(motion.div)`
  background: white;
  padding: 40px 30px;
  border-radius: 16px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
  text-align: left;
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 20px 25px rgba(0, 0, 0, 0.1);
  }
  
  .icon {
    width: 50px;
    height: 50px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 20px;
    color: white;
  }
  
  h3 {
    font-size: 1.5rem;
    font-weight: 600;
    color: #1a202c;
    margin: 0 0 12px 0;
  }
  
  p {
    color: #4a5568;
    line-height: 1.6;
    margin: 0;
  }
`;

const VideoSection = styled.section`
  padding: 80px 0;
  background: white;
`;

const VideoContainer = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  text-align: center;
`;

const VideoPlayer = styled.div`
  position: relative;
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
  aspect-ratio: 16/9;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.3);
  }
`;

const PlayButton = styled(motion.button)`
  background: rgba(255, 255, 255, 0.9);
  border: none;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 1;
  
  &:hover {
    background: white;
  }
`;

const MainContent: React.FC = () => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.6
      }
    }
  };

  return (
    <ContentContainer>
      <HeroSection>
        <HeroContent>
          <motion.div
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            <HeroText>
              <h1>Better health. Within reach. Every day.</h1>
              <p>
                As a global pharmaceutical company, at Hikma we are creating high-quality 
                products and making them accessible to those who need them, helping to 
                shape a healthier world that enriches all our communities.
              </p>
              <CTAButton
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                Learn more
                <ArrowRight size={20} />
              </CTAButton>
            </HeroText>
          </motion.div>
          
          <motion.div
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <HeroVisual>
              <HeroImage>
                <span>Hikma AI Assistant</span>
              </HeroImage>
              
              <FloatingCard
                style={{ top: '20px', right: '-20px' }}
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 1, duration: 0.6 }}
              >
                <div style={{ width: '12px', height: '12px', background: '#10b981', borderRadius: '50%' }}></div>
                AI Assistant Online
              </FloatingCard>
              
              <FloatingCard
                style={{ bottom: '20px', left: '-20px' }}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 1.2, duration: 0.6 }}
              >
                <TrendingUp size={16} color="#ff4757" />
                800+ Products Available
              </FloatingCard>
            </HeroVisual>
          </motion.div>
        </HeroContent>
      </HeroSection>

      <StatsSection>
        <StatsContainer>
          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            <StatsGrid>
              <StatCard variants={itemVariants}>
                <div className="icon">
                  <Globe size={24} />
                </div>
                <h3>50+</h3>
                <p>Years of Excellence</p>
              </StatCard>
              
              <StatCard variants={itemVariants}>
                <div className="icon">
                  <Award size={24} />
                </div>
                <h3>800+</h3>
                <p>High-Quality Products</p>
              </StatCard>
              
              <StatCard variants={itemVariants}>
                <div className="icon">
                  <Users size={24} />
                </div>
                <h3>8,000+</h3>
                <p>Dedicated Employees</p>
              </StatCard>
              
              <StatCard variants={itemVariants}>
                <div className="icon">
                  <TrendingUp size={24} />
                </div>
                <h3>$2.8B</h3>
                <p>Annual Revenue</p>
              </StatCard>
            </StatsGrid>
          </motion.div>
        </StatsContainer>
      </StatsSection>

      <FeaturesSection>
        <FeaturesContainer>
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8 }}
          >
            <SectionTitle>What we do</SectionTitle>
            <SectionSubtitle>
              For almost 50 years we've been creating high-quality medicines and 
              making them accessible to the people who need them.
            </SectionSubtitle>
          </motion.div>
          
          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            <FeaturesGrid>
              <FeatureCard variants={itemVariants}>
                <div className="icon">
                  <Award size={24} />
                </div>
                <h3>Generics</h3>
                <p>
                  High-quality generic medicines that provide affordable healthcare 
                  solutions across multiple therapeutic areas.
                </p>
              </FeatureCard>
              
              <FeatureCard variants={itemVariants}>
                <div className="icon">
                  <Users size={24} />
                </div>
                <h3>Injectables</h3>
                <p>
                  Comprehensive portfolio of injectable medicines for hospitals 
                  and healthcare providers worldwide.
                </p>
              </FeatureCard>
              
              <FeatureCard variants={itemVariants}>
                <div className="icon">
                  <Globe size={24} />
                </div>
                <h3>Branded</h3>
                <p>
                  Innovative branded pharmaceuticals focused on key therapeutic 
                  areas in the MENA region.
                </p>
              </FeatureCard>
            </FeaturesGrid>
          </motion.div>
        </FeaturesContainer>
      </FeaturesSection>

      <VideoSection>
        <VideoContainer>
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8 }}
          >
            <SectionTitle>Discover Hikma</SectionTitle>
            <SectionSubtitle>
              Learn more about our commitment to better health and our journey 
              of nearly five decades in pharmaceutical excellence.
            </SectionSubtitle>
          </motion.div>
          
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <VideoPlayer>
              <PlayButton
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
              >
                <Play size={32} color="#667eea" />
              </PlayButton>
            </VideoPlayer>
          </motion.div>
        </VideoContainer>
      </VideoSection>
    </ContentContainer>
  );
};

export default MainContent;
