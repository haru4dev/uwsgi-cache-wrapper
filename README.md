# uwsgi-cache-wrapper

uWSGI の 共有メモリキャッシュを扱うためのラッパー/デコレータを提供します。

## 概要
- GlobalProcessCache: uWSGI のキャッシュ API を安全に包むラッパー。`get`/`set`/`delete` を提供
- memoize(ttl=...): 引数が同じであれば同じ戻り値を返す関数デコレータ（プロセス間共有）
  - キーは名前空間と引数で設定
  - 引数はプリミティブ型を前提
  - 戻り値は JSON シリアライズ可能である必要があります

## 実行方法（Docker/uWSGI）
```
make up           
make pip-install
make serve        # uWSGI起動

# 別ターミナル
make test         # テスト
```

## 他プロジェクトへの導入
1) uWSGI 側で in-memory cache を有効化（例）
```
cache2 = name=default,items=2048,blocksize=64
```

2) 関数にデコレータを付与
```python
from cache_wrapper import memoize

@memoize(ttl=300)
def heavy(a: int, b: int) -> int:
    return a + b
```

