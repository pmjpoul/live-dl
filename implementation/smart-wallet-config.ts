/**
 * Smart Wallet Configuration
 * ERC-4337 Account Abstraction 기반 스마트 월렛 설정
 */

export interface SmartWalletConfig {
  // 체인 설정
  chains: ChainConfig[];
  
  // Account Abstraction 설정
  accountAbstraction: {
    bundlerUrl: string;
    paymasterUrl?: string;
    entryPoint: string;
  };
  
  // 보안 설정
  security: SecurityConfig;
  
  // 트레이딩 설정
  trading: TradingConfig;
}

interface ChainConfig {
  chainId: number;
  name: string;
  rpcUrl: string;
  explorer: string;
  nativeCurrency: {
    name: string;
    symbol: string;
    decimals: number;
  };
  // DEX 라우터 주소
  routers: {
    uniswapV3?: string;
    sushiswap?: string;
    pancakeswap?: string;
    [key: string]: string | undefined;
  };
}

interface SecurityConfig {
  // 멀티시그 설정
  multisig: {
    enabled: boolean;
    threshold: number;
    owners: string[];
  };
  
  // 거래 제한
  limits: {
    dailyLimit: string; // Wei 단위
    perTransactionLimit: string;
    whitelistedTokens: string[];
  };
  
  // MEV 보호
  mevProtection: {
    enabled: boolean;
    flashbotsRpc?: string;
    privateMempool: boolean;
  };
}

interface TradingConfig {
  // 슬리피지 설정
  slippage: {
    default: number; // 0.5% = 50
    max: number; // 3% = 300
  };
  
  // 가스 설정
  gas: {
    maxPriorityFeePerGas: string;
    maxFeePerGas: string;
    gasLimit: string;
  };
  
  // 자동 거래 설정
  automation: {
    enabled: boolean;
    strategies: string[]; // 활성화할 전략 ID
    stopLoss: number; // -2% = -200
    takeProfit: number; // 5% = 500
  };
}

// 기본 설정
export const defaultConfig: SmartWalletConfig = {
  chains: [
    {
      chainId: 8453, // Base
      name: 'Base',
      rpcUrl: process.env.BASE_RPC_URL || 'https://mainnet.base.org',
      explorer: 'https://basescan.org',
      nativeCurrency: {
        name: 'Ethereum',
        symbol: 'ETH',
        decimals: 18
      },
      routers: {
        uniswapV3: '0x2626664c2603336E57B271c5C0b26F421741e481',
        sushiswap: '0x6BDED42c6DA8FBf0d2bA55B2fa120C5e0c8D7891'
      }
    },
    {
      chainId: 42161, // Arbitrum One
      name: 'Arbitrum One',
      rpcUrl: process.env.ARBITRUM_RPC_URL || 'https://arb1.arbitrum.io/rpc',
      explorer: 'https://arbiscan.io',
      nativeCurrency: {
        name: 'Ethereum',
        symbol: 'ETH',
        decimals: 18
      },
      routers: {
        uniswapV3: '0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45',
        sushiswap: '0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506'
      }
    }
  ],
  
  accountAbstraction: {
    bundlerUrl: process.env.BUNDLER_URL || 'https://bundler.biconomy.io/api/v2/8453/abc',
    paymasterUrl: process.env.PAYMASTER_URL,
    entryPoint: '0x5FF137D4b0FDCD49DcA30c7CF57E578a026d2789' // ERC-4337 EntryPoint
  },
  
  security: {
    multisig: {
      enabled: false,
      threshold: 2,
      owners: []
    },
    limits: {
      dailyLimit: '1000000000000000000', // 1 ETH
      perTransactionLimit: '100000000000000000', // 0.1 ETH
      whitelistedTokens: [
        '0x4200000000000000000000000000000000000006', // WETH on Base
        '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913', // USDC on Base
      ]
    },
    mevProtection: {
      enabled: true,
      flashbotsRpc: 'https://rpc.flashbots.net',
      privateMempool: true
    }
  },
  
  trading: {
    slippage: {
      default: 50, // 0.5%
      max: 300 // 3%
    },
    gas: {
      maxPriorityFeePerGas: '1000000000', // 1 Gwei
      maxFeePerGas: '50000000000', // 50 Gwei
      gasLimit: '500000'
    },
    automation: {
      enabled: true,
      strategies: ['arbitrage', 'sniper', 'trend_following'],
      stopLoss: -200, // -2%
      takeProfit: 500 // 5%
    }
  }
};

// 환경별 설정 로더
export function loadConfig(env: 'development' | 'staging' | 'production'): SmartWalletConfig {
  const config = { ...defaultConfig };
  
  if (env === 'development') {
    // 테스트넷 설정
    config.chains = [
      {
        chainId: 84532, // Base Sepolia
        name: 'Base Sepolia',
        rpcUrl: 'https://sepolia.base.org',
        explorer: 'https://sepolia.basescan.org',
        nativeCurrency: {
          name: 'Ethereum',
          symbol: 'ETH',
          decimals: 18
        },
        routers: {
          uniswapV3: '0x0000000000000000000000000000000000000000' // 테스트넷 주소
        }
      }
    ];
  }
  
  return config;
}