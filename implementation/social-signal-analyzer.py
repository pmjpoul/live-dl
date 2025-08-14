"""
Social Signal Analyzer
X(Twitter) 및 온체인 소셜 데이터 분석 엔진
"""

import asyncio
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import aiohttp
import numpy as np
from textblob import TextBlob
import re

@dataclass
class SocialSignal:
    """소셜 시그널 데이터 구조"""
    timestamp: datetime
    source: str  # 'twitter', 'lens', 'farcaster'
    content: str
    author: str
    followers: int
    engagement: int  # likes + retweets + comments
    sentiment: float  # -1.0 ~ 1.0
    tokens_mentioned: List[str]
    influence_score: float

class SocialSignalAnalyzer:
    """소셜 시그널 수집 및 분석 클래스"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.twitter_bearer_token = config.get('twitter_bearer_token')
        self.lens_api_url = config.get('lens_api_url', 'https://api.lens.xyz')
        self.min_follower_count = config.get('min_follower_count', 10000)
        self.token_patterns = self._compile_token_patterns()
        
    def _compile_token_patterns(self) -> Dict[str, re.Pattern]:
        """토큰 멘션 패턴 컴파일"""
        patterns = {
            'ticker': re.compile(r'\$([A-Z]{2,10})\b'),
            'cashtag': re.compile(r'#([A-Z]{2,10})\b'),
            'contract': re.compile(r'0x[a-fA-F0-9]{40}'),
        }
        return patterns
    
    async def collect_twitter_signals(self, 
                                     query: str, 
                                     max_results: int = 100) -> List[SocialSignal]:
        """Twitter/X에서 시그널 수집"""
        signals = []
        
        headers = {
            'Authorization': f'Bearer {self.twitter_bearer_token}',
            'User-Agent': 'v2FilteredStreamPython'
        }
        
        # Twitter API v2 endpoint
        url = 'https://api.twitter.com/2/tweets/search/recent'
        params = {
            'query': f'{query} -is:retweet lang:en',
            'max_results': min(max_results, 100),
            'tweet.fields': 'created_at,author_id,public_metrics,context_annotations',
            'user.fields': 'public_metrics,verified',
            'expansions': 'author_id'
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    tweets = data.get('data', [])
                    users = {u['id']: u for u in data.get('includes', {}).get('users', [])}
                    
                    for tweet in tweets:
                        author = users.get(tweet['author_id'], {})
                        followers = author.get('public_metrics', {}).get('followers_count', 0)
                        
                        # 최소 팔로워 수 필터링
                        if followers < self.min_follower_count:
                            continue
                        
                        signal = SocialSignal(
                            timestamp=datetime.fromisoformat(tweet['created_at'].replace('Z', '+00:00')),
                            source='twitter',
                            content=tweet['text'],
                            author=author.get('username', 'unknown'),
                            followers=followers,
                            engagement=sum([
                                tweet['public_metrics'].get('like_count', 0),
                                tweet['public_metrics'].get('retweet_count', 0),
                                tweet['public_metrics'].get('reply_count', 0)
                            ]),
                            sentiment=self._analyze_sentiment(tweet['text']),
                            tokens_mentioned=self._extract_tokens(tweet['text']),
                            influence_score=self._calculate_influence_score(author, tweet)
                        )
                        signals.append(signal)
        
        return signals
    
    async def collect_lens_signals(self, profiles: List[str]) -> List[SocialSignal]:
        """Lens Protocol에서 시그널 수집"""
        signals = []
        
        query = """
        query Publications($profileIds: [ProfileId!]) {
            publications(request: {
                profileIds: $profileIds,
                publicationTypes: [POST],
                limit: 50
            }) {
                items {
                    ... on Post {
                        id
                        profile {
                            handle
                            stats {
                                totalFollowers
                            }
                        }
                        metadata {
                            content
                        }
                        stats {
                            totalAmountOfMirrors
                            totalAmountOfCollects
                            totalAmountOfComments
                        }
                        createdAt
                    }
                }
            }
        }
        """
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f'{self.lens_api_url}/graphql',
                json={'query': query, 'variables': {'profileIds': profiles}}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    publications = data.get('data', {}).get('publications', {}).get('items', [])
                    
                    for pub in publications:
                        signal = SocialSignal(
                            timestamp=datetime.fromisoformat(pub['createdAt']),
                            source='lens',
                            content=pub['metadata']['content'],
                            author=pub['profile']['handle'],
                            followers=pub['profile']['stats']['totalFollowers'],
                            engagement=sum([
                                pub['stats']['totalAmountOfMirrors'],
                                pub['stats']['totalAmountOfCollects'],
                                pub['stats']['totalAmountOfComments']
                            ]),
                            sentiment=self._analyze_sentiment(pub['metadata']['content']),
                            tokens_mentioned=self._extract_tokens(pub['metadata']['content']),
                            influence_score=self._calculate_lens_influence(pub)
                        )
                        signals.append(signal)
        
        return signals
    
    def _analyze_sentiment(self, text: str) -> float:
        """텍스트 감성 분석"""
        # 크립토 특화 키워드
        bullish_keywords = ['moon', 'bullish', 'pump', 'gem', 'alpha', 'buy', 'long']
        bearish_keywords = ['dump', 'bearish', 'sell', 'short', 'rug', 'scam', 'crash']
        
        text_lower = text.lower()
        
        # 키워드 기반 가중치
        keyword_score = 0
        for word in bullish_keywords:
            if word in text_lower:
                keyword_score += 0.2
        for word in bearish_keywords:
            if word in text_lower:
                keyword_score -= 0.2
        
        # TextBlob 감성 분석
        blob = TextBlob(text)
        sentiment_score = blob.sentiment.polarity
        
        # 결합 점수 (키워드 가중치 70%, TextBlob 30%)
        final_score = (keyword_score * 0.7) + (sentiment_score * 0.3)
        
        # -1 ~ 1 범위로 정규화
        return max(-1.0, min(1.0, final_score))
    
    def _extract_tokens(self, text: str) -> List[str]:
        """텍스트에서 토큰 심볼 추출"""
        tokens = set()
        
        # $ 심볼 추출 (예: $BTC, $ETH)
        for match in self.token_patterns['ticker'].findall(text):
            tokens.add(match.upper())
        
        # 해시태그 추출
        for match in self.token_patterns['cashtag'].findall(text):
            tokens.add(match.upper())
        
        # 컨트랙트 주소 추출
        for match in self.token_patterns['contract'].findall(text):
            tokens.add(match.lower())
        
        return list(tokens)
    
    def _calculate_influence_score(self, author: Dict, tweet: Dict) -> float:
        """인플루언서 영향력 점수 계산"""
        followers = author.get('public_metrics', {}).get('followers_count', 0)
        engagement = sum([
            tweet['public_metrics'].get('like_count', 0),
            tweet['public_metrics'].get('retweet_count', 0),
            tweet['public_metrics'].get('reply_count', 0)
        ])
        
        # 로그 스케일 적용
        follower_score = np.log10(max(followers, 1)) / 7  # 10M followers = 1.0
        engagement_rate = engagement / max(followers, 1) if followers > 0 else 0
        
        # 검증 배지 보너스
        verified_bonus = 0.1 if author.get('verified', False) else 0
        
        # 최종 점수 (0 ~ 1)
        score = (follower_score * 0.5) + (engagement_rate * 100 * 0.4) + verified_bonus
        return min(1.0, score)
    
    def _calculate_lens_influence(self, publication: Dict) -> float:
        """Lens Protocol 영향력 점수 계산"""
        followers = publication['profile']['stats']['totalFollowers']
        engagement = sum([
            publication['stats']['totalAmountOfMirrors'],
            publication['stats']['totalAmountOfCollects'],
            publication['stats']['totalAmountOfComments']
        ])
        
        follower_score = np.log10(max(followers, 1)) / 6  # 1M followers = 1.0
        engagement_rate = engagement / max(followers, 1) if followers > 0 else 0
        
        score = (follower_score * 0.6) + (engagement_rate * 100 * 0.4)
        return min(1.0, score)
    
    async def aggregate_signals(self, 
                               time_window: timedelta = timedelta(hours=1)) -> Dict[str, float]:
        """시간 윈도우 내 시그널 집계"""
        cutoff_time = datetime.utcnow() - time_window
        
        # 여러 소스에서 시그널 수집
        all_signals = []
        
        # 주요 크립토 키워드로 검색
        queries = ['crypto', 'defi', 'ethereum', 'bitcoin', 'altcoin']
        for query in queries:
            signals = await self.collect_twitter_signals(query, max_results=50)
            all_signals.extend(signals)
        
        # 시간 필터링
        recent_signals = [s for s in all_signals if s.timestamp > cutoff_time]
        
        # 토큰별 집계
        token_scores = {}
        for signal in recent_signals:
            for token in signal.tokens_mentioned:
                if token not in token_scores:
                    token_scores[token] = {
                        'sentiment_sum': 0,
                        'influence_sum': 0,
                        'mention_count': 0
                    }
                
                token_scores[token]['sentiment_sum'] += signal.sentiment * signal.influence_score
                token_scores[token]['influence_sum'] += signal.influence_score
                token_scores[token]['mention_count'] += 1
        
        # 최종 점수 계산
        final_scores = {}
        for token, scores in token_scores.items():
            if scores['mention_count'] >= 3:  # 최소 3번 이상 언급
                avg_sentiment = scores['sentiment_sum'] / scores['influence_sum']
                momentum = np.log10(scores['mention_count']) / 2  # 멘션 모멘텀
                
                final_scores[token] = {
                    'score': (avg_sentiment + momentum) / 2,
                    'sentiment': avg_sentiment,
                    'mentions': scores['mention_count'],
                    'influence': scores['influence_sum'] / scores['mention_count']
                }
        
        # 점수 기준 정렬
        sorted_scores = dict(sorted(
            final_scores.items(), 
            key=lambda x: x[1]['score'], 
            reverse=True
        ))
        
        return sorted_scores

# 사용 예시
async def main():
    config = {
        'twitter_bearer_token': 'YOUR_TWITTER_BEARER_TOKEN',
        'min_follower_count': 10000
    }
    
    analyzer = SocialSignalAnalyzer(config)
    
    # 시그널 수집 및 분석
    token_scores = await analyzer.aggregate_signals(time_window=timedelta(hours=4))
    
    # 상위 10개 토큰 출력
    print("Top 10 Trending Tokens:")
    for i, (token, data) in enumerate(list(token_scores.items())[:10], 1):
        print(f"{i}. {token}")
        print(f"   Score: {data['score']:.3f}")
        print(f"   Sentiment: {data['sentiment']:.3f}")
        print(f"   Mentions: {data['mentions']}")
        print(f"   Avg Influence: {data['influence']:.3f}")
        print()

if __name__ == "__main__":
    asyncio.run(main())