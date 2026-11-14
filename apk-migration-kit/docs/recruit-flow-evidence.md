# Recruit/refresh flow evidence

Scope: BattleScene.ls and decoded/js/bundle.js. No rewrite/APK changes.

## Scene controls

`decoded/scene/BattleScene.ls` has the following battle controls under the root box:

- `goldBg` at x=32,y=104, skin `resources/img/battleUI/goldBg.png`, with `goldNum` text default `250`.
- `shovelAd` at x=590,y=1121, skin `resources/img/battleUI/ad/shovelAd0.png`; child `shovelAdBg`, `shovelAdImg`, `shovelNum`.
- `deckBtn` sprite, child `deckLight` and `deck` skin `resources/img/battleUI/deckBtn1.png`.
- `refreshBtn` skin `resources/img/battleUI/btn3.png`, child `refreshBtnMask`; child `goldImg` and `goldNumTxt` default `10`.
- `round` text default `第1波`.

No node named recruit occurs in BattleScene.ls. The relevant ordinary “补牌” control is `refreshBtn`; `deckBtn` opens the deck dialog. The shovel/ad control is separate.

## Exact purchase/refresh function

At bundle offset ~445141, method `HY(t,s)` (class owning the battle map) is:

```js
HY(t,s){
  const {Sm}=t,
    i=s ? this.mw.vu.gold : this.mw.vu.Ji,
    h=s ? this.mw.vu.fi : this.mw.vu.gi;
  return i<h
    ? (s && it.instance().showTip("金币不足"), {success:false, reason:"金币不足"})
    : (
      s ? (this.mw.vu.gold-=h, this.mw.vu.fi+=2)
        : (this.mw.vu.Ji-=h, this.mw.vu.gi+=2),
      this.cX(s),
      s || (this.uX(), this.zY()),
      {success:true}
    )
}
```

The battle `refreshBtn` invokes `Ln.instance().YY({type:2,Sm:true,onComplete:()=>{}})` (offset ~555412); on success it calls `X$()`, which refreshes `goldNumTxt` from `this.mw.vu.fi`. Thus the confirmed gold refresh cost starts at `fi=10` and increases by 2 after each successful gold refresh: 10, 12, 14, …; the condition is current `gold >= fi`. `s=false` is a different non-gold/prop route using `Ji` and `gi`, followed by `uX()` and `zY()`, and is not identified as the ordinary gold refresh button.

At load, `this.goldNumTxt.text=this.mw.vu.fi.toString()` and `this.Tq=this.mw.vu.gold>=this.mw.vu.fi` (offset ~549112), confirming the button's affordability display.

## Unit draw flow

In `HY`, the successful non-gold branch calls `uX()` and `zY()`. At offset ~445313, `uX()` obtains a draw array with `rn.instance().WO(!1)` repeatedly for `this.mw.map.fe` slots. `fe=5` in map config, so the refresh operation deals five generated entries. The branch filters farmer (`"农"`) when `xi<2`, then places generated entries. The full draw weighting and `WO` implementation still needs separate extraction.

## Other exact initial values

Battle state class `d` constructor (offset ~6753) includes:

```js
this.fi=10; this.gi=10; this.mi=3; this.wi=3; this._gold=0;
```

`gameOver()` resets `fi=10`, `gi=10`, and `_gold=0`. These are exact initial/reset values for battle-side refresh/prop counters and gold; `mi/wi` semantics are not assumed.

This evidence does not prove a separate “征兵” fee. The named button is refresh/deal (`refreshBtn`) and its first confirmed gold cost is 10. Do not map the old rewrite `recruitCost=3` to the original.

## Still unknown

- Full `rn.WO` draw distribution and exact generated unit IDs.
- Whether the UI's “refresh” should be translated as “补牌” in the rewritten Chinese UI.
- Complete initial five-slot contents and all combat state values.
- `Ln.YY(type:2)` prop/ad wrapper behavior; this report only follows the confirmed gold path.
