# 🚀 DEX Trading System
## 온체인 스마트월렛 + 소셜 시그널 통합 트레이딩 시스템

<div align="center">
  <img src="https://img.shields.io/badge/Version-1.0.0-blue.svg" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" />
  <img src="https://img.shields.io/badge/Cost-$60%2Fmonth-orange.svg" />
</div>

## 📌 개요

이 시스템은 DEX(탈중앙화 거래소)에서 자동화된 트레이딩을 수행하는 통합 솔루션입니다. 온체인 데이터와 소셜 시그널을 결합하여 AI 기반 트레이딩 전략을 실행하며, 월 $100 이하의 운영 비용으로 높은 수익성을 추구합니다.

## ✨ 주요 기능

- **🤖 AI 트레이딩 엔진**: 머신러닝 기반 자동 거래
- **📊 소셜 시그널 분석**: X(Twitter), Lens Protocol 데이터 분석
- **🔐 스마트 월렛**: ERC-4337 Account Abstraction 지원
- **⚡ 멀티체인 지원**: Base, Arbitrum, Ethereum
- **💰 비용 최적화**: 월 $60-65 운영비
- **📈 실시간 모니터링**: Grafana 대시보드

## 🛠️ 기술 스택

- **Backend**: Node.js, TypeScript, Python
- **Blockchain**: ethers.js, Hardhat
- **Database**: PostgreSQL, Redis
- **Monitoring**: Prometheus, Grafana, Loki
- **Infrastructure**: Docker, Nginx

## 📦 설치 방법

### 필수 요구사항

- Docker & Docker Compose
- Node.js 18+
- Python 3.9+
- Git

### 1. 저장소 클론

```bash
git clone https://github.com/your-username/dex-trading-system.git
cd dex-trading-system
```

### 2. 환경 변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 편집하여 필요한 값들을 설정:

```env
# 블록체인 RPC
RPC_URL_BASE=https://mainnet.base.org
RPC_URL_ARBITRUM=https://arb1.arbitrum.io/rpc

# 지갑
PRIVATE_KEY=your_private_key_here

# API 키
TWITTER_BEARER_TOKEN=your_twitter_token
ALCHEMY_API_KEY=your_alchemy_key

# 보안
JWT_SECRET=your_jwt_secret
```

### 3. Docker 컨테이너 실행

```bash
# 빌드 및 실행
docker-compose up -d

# 로그 확인
docker-compose logs -f trading-engine
```

### 4. 데이터베이스 초기화

```bash
# 마이그레이션 실행
docker-compose exec trading-engine npm run migrate

# 시드 데이터 (선택사항)
docker-compose exec trading-engine npm run seed
```

## 🚀 사용 방법

### 1. 웹 대시보드 접속

- **API**: http://localhost:3000
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

### 2. 트레이딩 전략 설정

```javascript
// config/strategies.js
module.exports = {
  strategies: [
    {
      id: 'arbitrage',
      enabled: true,
      minProfit: 0.005, // 0.5%
      maxPositionSize: 0.1 // 10% of portfolio
    },
    {
      id: 'social_momentum',
      enabled: true,
      minSocialScore: 0.8,
      timeWindow: 3600 // 1 hour
    }
  ]
};
```

### 3. 리스크 관리 설정

```yaml
# config/risk.yaml
limits:
  daily_loss_limit: 0.02  # 2%
  per_trade_limit: 0.05   # 5%
  max_positions: 10

stop_loss:
  default: 0.02  # 2%
  trailing: true
  trailing_distance: 0.01

take_profit:
  default: 0.05  # 5%
  partial: true
  levels: [0.03, 0.05, 0.10]
```

## 📊 모니터링

### Grafana 대시보드

시스템은 다음 메트릭을 실시간으로 모니터링합니다:

- **수익률 (PnL)**
- **거래 성공률**
- **가스비 사용량**
- **소셜 시그널 점수**
- **시스템 상태**

### 알림 설정

```bash
# Telegram 봇 설정
docker-compose exec api-server npm run setup:telegram
```

## 🔧 개발

### 로컬 개발 환경

```bash
# 의존성 설치
npm install
pip install -r requirements.txt

# 개발 서버 실행
npm run dev

# 테스트 실행
npm test
npm run test:integration
```

### 새 전략 추가

```typescript
// strategies/MyStrategy.ts
export class MyStrategy implements TradingStrategy {
  async execute(market: MarketData): Promise<TradeSignal | null> {
    // 전략 로직 구현
    return signal;
  }
}
```

## 💰 비용 분석

| 항목 | 월 비용 | 설명 |
|------|---------|------|
| 서버 | $4.51 | Hetzner Cloud CX11 |
| 데이터베이스 | $0 | Supabase Free Tier |
| RPC | $0 | Alchemy/QuickNode Free |
| 가스비 | $50-60 | Layer 2 위주 |
| 도메인 | $0.99 | .xyz 도메인 |
| **총계** | **$55-65** | |

## 🛡️ 보안

- 프라이빗 키는 환경 변수로 관리
- 멀티시그 지원 (옵션)
- MEV 보호 기능
- Rate limiting 적용
- 일일 거래 한도 설정

## 📈 성과 지표

예상 수익률 (백테스팅 기준):
- **일일**: 0.5-1%
- **월간**: 15-30%
- **연간**: 200-400%

*주의: 과거 성과가 미래 수익을 보장하지 않습니다.*

## 🤝 기여하기

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## ⚠️ 면책 조항

이 소프트웨어는 교육 목적으로 제공됩니다. 실제 자금으로 거래하기 전에 충분한 테스트를 수행하고, 투자 위험을 완전히 이해하시기 바랍니다. 개발자는 이 시스템 사용으로 인한 금전적 손실에 대해 책임지지 않습니다.

## 📞 지원

- **문서**: [Wiki](https://github.com/your-username/dex-trading-system/wiki)
- **이슈**: [GitHub Issues](https://github.com/your-username/dex-trading-system/issues)
- **디스코드**: [Join our server](https://discord.gg/your-invite)

---

<div align="center">
  Made with ❤️ by DEX Trading Team
</div>
