import re,sys
B=sys.argv[1]+'/V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile/'
def rd(f): return open(B+f,encoding='utf-8').read()
def wr(f,s): open(B+f,'w',encoding='utf-8').write(s)
def sub(s,old,new):
    assert old in s,'missing: '+old
    return s.replace(old,new,1)
def imports(s,names):
    return re.sub(r'(?m)^(package .*\n)',lambda m:m[1]+''.join(f'\nimport {n}' for n in names.split() if f'import {n}\n' not in s),s,count=1)

# Add a real Android string resource so labels follow the selected app language.
RES=sys.argv[1]+'/V2rayNG/app/src/main/res'
def ensure_string(directory,name,value):
    import os
    os.makedirs(directory,exist_ok=True)
    path=os.path.join(directory,'strings.xml')
    if os.path.exists(path):
        data=open(path,encoding='utf-8').read()
    else:
        data='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n</resources>\n'
    pattern=rf'<string\s+name=[\"\']{re.escape(name)}[\"\'][^>]*>.*?</string>'
    entry=f'<string name="{name}">{value}</string>'
    if re.search(pattern,data,re.S):
        data=re.sub(pattern,entry,data,count=1,flags=re.S)
    else:
        data=re.sub(r'</resources>',f'    {entry}\n</resources>',data,count=1)
    open(path,'w',encoding='utf-8').write(data)

ensure_string(RES+'/values','home','Home')
ensure_string(RES+'/values-fa','home','خانه')

# 1) theme: always dark, red accent, crow background
s=rd('compose/Theme.kt')
a=s.index('private val DarkColor');z=s.index('// Semantic Colors')
d=s[a:z]
for k,v in dict(primary='FFFF453A',onPrimary='FFFFFFFF',primaryContainer='FF5C0F18',onPrimaryContainer='FFFFFFFF',secondary='FFFF6961',background='00000000',onBackground='FFFFFFFF',surface='FF0E0C11',onSurface='FFFFFFFF',onSurfaceVariant='FFA1A1A8',surfaceContainerLow='FF17151B',surfaceContainer='E61E1C22',surfaceContainerHigh='F227252C',outlineVariant='33FFFFFF',surfaceTint='FFFF453A').items():
    d,n=re.subn(rf'(?m)^(\s+{k} = )Color\(0x\w+\)',rf'\g<1>Color(0x{v})',d);assert n==1,k
s=s[:a]+d+s[z:]
s=sub(s,'darkTheme: Boolean = resolveDarkTheme(),','darkTheme: Boolean = true,')
s=sub(s,'dynamicColor && Build.VERSION.SDK_INT','false && dynamicColor && Build.VERSION.SDK_INT')
s=sub(s,'Box(modifier = Modifier.fillMaxSize()) {','Box(modifier = Modifier.fillMaxSize().crowBackground()) {')
s+='''
private const val FLY = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Drawn once per size and cached, so scrolling stays cheap.
private fun Modifier.crowBackground(): Modifier = drawWithCache {
    val crow = PathParser().parsePathString(FLY).toPath()
    val glow = Brush.radialGradient(
        listOf(Color(0x99E0182D), Color(0x447A0A18), Color.Transparent),
        center = Offset(size.width / 2, size.height * 0.28f),
        radius = size.width * 0.8f
    )
    val u = size.width / 390f
    val spots = listOf(floatArrayOf(20f, 150f, .5f), floatArrayOf(290f, 110f, .4f), floatArrayOf(300f, 360f, .5f),
        floatArrayOf(15f, 450f, .3f), floatArrayOf(160f, 70f, .2f), floatArrayOf(120f, 640f, .8f))
    onDrawBehind {
        drawRect(Color(0xFF08080C))
        drawRect(glow)
        spots.forEach { p ->
            withTransform({
                translate(p[0] * u, p[1] * u)
                scale(p[2] * u, p[2] * u, pivot = Offset.Zero)
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
s=imports(s,'androidx.compose.ui.draw.drawWithCache androidx.compose.ui.geometry.Offset androidx.compose.ui.graphics.Brush androidx.compose.ui.graphics.drawscope.withTransform androidx.compose.ui.graphics.vector.PathParser')
wr('compose/Theme.kt',s)

# 2) Opaque connection controls + iOS-inspired tab bar with a detailed crow connect button
s=rd('main/component/MainBottomBar.kt')
i=s.index('/**\n * Connection status bar')
s=s[:i]+'''@Composable
fun MainBottomBar(
    displayText: String,
    isRunning: Boolean,
    isDarkTheme: Boolean,
    onAction: (MainAction) -> Unit,
    modifier: Modifier = Modifier,
    onNavigate: (MainDestination) -> Unit = {}
) {
    Column(
        modifier = modifier
            .widthIn(max = 480.dp)
            .fillMaxWidth()
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(9.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(24.dp))
                .background(MaterialTheme.colorScheme.surfaceContainerHigh)
                .clickable { onAction(MainAction.TestCurrentServer) }
                .padding(start = 18.dp, end = 10.dp, top = 10.dp, bottom = 10.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = displayText,
                modifier = Modifier.weight(1f).padding(end = 10.dp),
                style = MaterialTheme.typography.bodyMedium,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis
            )
            CrowConnectButton(
                isRunning = isRunning,
                onClick = { onAction(MainAction.ToggleService) }
            )
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(25.dp))
                .background(MaterialTheme.colorScheme.surfaceContainer)
                .padding(6.dp)
        ) {
            listOf<Pair<Int, MainDestination?>>(
                R.drawable.ic_play_24dp to null,
                MainDestination.Subscriptions.iconRes to MainDestination.Subscriptions,
                MainDestination.Settings.iconRes to MainDestination.Settings
            ).forEach { (icon, target) ->
                val title = if (target == null) stringResource(R.string.home) else stringResource(target.labelRes)
                val selected = target == null
                val tint = if (selected) Color(0xFFFF625B) else Color(0xFFA1A1A8)
                Column(
                    modifier = Modifier.weight(1f).clip(RoundedCornerShape(19.dp))
                        .background(if (selected) Color(0xFF3A171D) else Color.Transparent)
                        .clickable { if (target != null) onNavigate(target) }
                        .padding(vertical = 8.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Icon(painterResource(icon), contentDescription = null, tint = tint)
                    Text(title, color = tint, style = MaterialTheme.typography.labelSmall, maxLines = 1)
                }
            }
        }
    }
}

@Composable
private fun CrowConnectButton(isRunning: Boolean, onClick: () -> Unit) {
    val accessibleLabel = stringResource(if (isRunning) R.string.acc_stop else R.string.acc_start)
    Canvas(
        modifier = Modifier
            .size(76.dp)
            .clip(CircleShape)
            .clickable(onClick = onClick)
            .semantics { contentDescription = accessibleLabel }
    ) {
        val center = Offset(size.width / 2f, size.height / 2f)
        val radius = size.minDimension / 2f
        val accent = if (isRunning) Color(0xFFFF514B) else Color(0xFF9D1827)
        drawCircle(
            brush = Brush.radialGradient(
                colors = listOf(accent.copy(alpha = 0.42f), Color(0xFF241016), Color(0xFF101014)),
                center = center,
                radius = radius
            )
        )
        drawCircle(color = accent.copy(alpha = 0.9f), radius = radius - 1.dp.toPx(), style = Stroke(width = 1.4.dp.toPx()))
        drawArc(
            color = Color.White.copy(alpha = 0.20f), startAngle = 205f, sweepAngle = 130f,
            useCenter = false, topLeft = Offset(radius * 0.18f, radius * 0.18f),
            size = Size(radius * 1.64f, radius * 1.64f), style = Stroke(width = 1.dp.toPx())
        )
        val bird = Path().apply {
            moveTo(size.width * 0.19f, size.height * 0.59f)
            cubicTo(size.width * 0.31f, size.height * 0.48f, size.width * 0.36f, size.height * 0.30f, size.width * 0.59f, size.height * 0.25f)
            lineTo(size.width * 0.53f, size.height * 0.39f)
            lineTo(size.width * 0.78f, size.height * 0.34f)
            lineTo(size.width * 0.64f, size.height * 0.48f)
            lineTo(size.width * 0.84f, size.height * 0.50f)
            lineTo(size.width * 0.62f, size.height * 0.57f)
            cubicTo(size.width * 0.56f, size.height * 0.73f, size.width * 0.38f, size.height * 0.78f, size.width * 0.25f, size.height * 0.68f)
            lineTo(size.width * 0.12f, size.height * 0.73f)
            lineTo(size.width * 0.19f, size.height * 0.59f)
            close()
        }
        drawPath(
            path = bird,
            brush = Brush.linearGradient(listOf(Color(0xFFFFFFFF), Color(0xFFB9B9C2), accent), start = Offset(0f, 0f), end = Offset(size.width, size.height))
        )
        drawCircle(color = Color(0xFF151116), radius = size.width * 0.018f, center = Offset(size.width * 0.56f, size.height * 0.39f))
        drawLine(accent.copy(alpha = 0.85f), Offset(size.width * 0.20f, size.height * 0.78f), Offset(size.width * 0.70f, size.height * 0.78f), strokeWidth = 1.2.dp.toPx())
    }
}
'''
s=imports(s,' '.join('androidx.compose.'+x for x in 'foundation.Canvas foundation.background foundation.clickable foundation.layout.Arrangement foundation.layout.Column foundation.layout.Row foundation.layout.WindowInsets foundation.layout.fillMaxWidth foundation.layout.navigationBars foundation.layout.padding foundation.layout.size foundation.layout.widthIn foundation.layout.windowInsetsPadding foundation.shape.CircleShape foundation.shape.RoundedCornerShape material3.Icon material3.MaterialTheme material3.Text runtime.Composable ui.Alignment ui.Modifier ui.draw.clip ui.graphics.Brush ui.graphics.Color ui.graphics.Path ui.graphics.StrokeCap ui.graphics.drawscope.Stroke ui.geometry.Offset ui.geometry.Size ui.res.painterResource ui.res.stringResource ui.semantics.contentDescription ui.semantics.semantics ui.text.style.TextOverflow ui.unit.dp'.split()))
wr('main/component/MainBottomBar.kt',s)
s=rd('main/component/MainScreen.kt')
s=sub(s,'onAction = onAction,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)','onAction = onAction,\n                    onNavigate = onNavigate,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)')
wr('main/component/MainScreen.kt',s)

# 3) rounded server cards and settings rows
card='.padding(horizontal = 12.dp, vertical = 4.dp)\n            .clip(RoundedCornerShape(16.dp))\n            .background(MaterialTheme.colorScheme.surface.copy(alpha = 0.34f))'
s=rd('main/component/MainServerPager.kt')
i=s.index('private fun ServerListItem(')
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .height(IntrinsicSize.Min)','.fillMaxWidth()\n            '+card+'\n            .height(IntrinsicSize.Min)')
wr('main/component/MainServerPager.kt',imports(s,'androidx.compose.foundation.shape.RoundedCornerShape'))
s=rd('compose/SettingsItem.kt')
i=s.index('private fun SettingsItemRow(')
settings_card='.padding(horizontal = 12.dp, vertical = 4.dp)\n            .clip(RoundedCornerShape(16.dp))\n            .background(MaterialTheme.colorScheme.surfaceContainer)'
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .then(','.fillMaxWidth()\n            '+settings_card+'\n            .then(')
wr('compose/SettingsItem.kt',imports(s,'androidx.compose.foundation.background androidx.compose.ui.draw.clip androidx.compose.foundation.shape.RoundedCornerShape'))

# 4) remove the hamburger navigation entry point; its destinations are available in Settings.
s=rd('main/component/MainTopBar.kt')
hamburger='''            } else {
                IconButton(onClick = onMenuClick) {
                    Icon(painterResource(R.drawable.ic_menu_24dp), contentDescription = stringResource(R.string.acc_open_menu))
                }
            }
'''
s=sub(s,hamburger,'''            }
''')
wr('main/component/MainTopBar.kt',s)

# 5) remove upstream ad and update links
s=rd('main/component/MainDrawer.kt')
s=sub(s,'    MainDestination.Promotion,\n','')
s=sub(s,'    MainDestination.CheckUpdate,\n','')
wr('main/component/MainDrawer.kt',s)
print('ItachiNet design applied')
