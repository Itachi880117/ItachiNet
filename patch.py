import re,sys
B=sys.argv[1]+'/V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile/'
def rd(f): return open(B+f,encoding='utf-8').read()
def wr(f,s): open(B+f,'w',encoding='utf-8').write(s)
def sub(s,old,new):
    assert old in s,'missing: '+old
    return s.replace(old,new,1)
def imports(s,names):
    return re.sub(r'(?m)^(package .*\n)',lambda m:m[1]+''.join(f'\nimport {n}' for n in names.split() if f'import {n}\n' not in s),s,count=1)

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
s+='''
// Liquid Glass look: tinted translucent fill with a bright top edge. No live blur, so lists stay smooth.
fun Modifier.glass(shape: Shape): Modifier = clip(shape)
    .background(Brush.verticalGradient(listOf(Color(0xCC3A3641), Color(0xB81A181F))))
    .border(1.dp, Brush.verticalGradient(listOf(Color(0x73FFFFFF), Color(0x12FFFFFF), Color(0x30FFFFFF))), shape)
'''
s=imports(s,'androidx.compose.ui.draw.clip androidx.compose.foundation.background androidx.compose.foundation.border androidx.compose.ui.graphics.Shape androidx.compose.ui.unit.dp androidx.compose.ui.draw.drawWithCache androidx.compose.ui.geometry.Offset androidx.compose.ui.graphics.Brush androidx.compose.ui.graphics.drawscope.withTransform androidx.compose.ui.graphics.vector.PathParser')
wr('compose/Theme.kt',s)

# 2) iOS style connect card + tab bar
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
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .glass(RoundedCornerShape(30.dp))
                .clickable { onAction(MainAction.TestCurrentServer) }
                .padding(horizontal = 20.dp, vertical = 16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f).padding(end = 12.dp)) {
                Text(if (isRunning) "متصل" else "قطع", style = MaterialTheme.typography.headlineSmall)
                Text(displayText, style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            val label = stringResource(if (isRunning) R.string.acc_stop else R.string.acc_start)
            Switch(
                checked = isRunning,
                onCheckedChange = { onAction(MainAction.ToggleService) },
                modifier = Modifier.scale(1.3f).semantics { contentDescription = label },
                colors = SwitchDefaults.colors(
                    checkedThumbColor = Color.White, checkedTrackColor = Color(0xFFD7192A),
                    uncheckedThumbColor = Color.White, uncheckedTrackColor = Color(0xFF48484F),
                    uncheckedBorderColor = Color.Transparent)
            )
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .glass(CircleShape)
                .padding(6.dp)
        ) {
            listOf<Pair<Int, MainDestination?>>(
                R.drawable.ic_play_24dp to null,
                MainDestination.Subscriptions.iconRes to MainDestination.Subscriptions,
                MainDestination.Settings.iconRes to MainDestination.Settings
            ).forEach { (icon, target) ->
                val title = if (target == null) "خانه" else stringResource(target.labelRes)
                val tint = if (target == null) Color(0xFFFF453A) else Color(0xFFA1A1A8)
                Column(
                    modifier = Modifier.weight(1f).clip(CircleShape)
                        .background(if (target == null) Color(0x26FFFFFF) else Color.Transparent)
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
'''
s=imports(s,' '.join('androidx.compose.'+x for x in 'foundation.layout.Arrangement foundation.layout.Column foundation.layout.Row foundation.shape.RoundedCornerShape material3.Switch material3.SwitchDefaults ui.draw.scale ui.draw.clip foundation.background foundation.clickable'.split()+['foundation.shape.CircleShape']))
wr('main/component/MainBottomBar.kt',imports(s,'com.v2ray.ang.ui.mobile.compose.glass'))
s=rd('main/component/MainScreen.kt')
s=sub(s,'onAction = onAction,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)','onAction = onAction,\n                    onNavigate = onNavigate,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)')
wr('main/component/MainScreen.kt',s)

# 3) rounded server cards and settings rows
card='.padding(horizontal = 12.dp, vertical = 4.dp)\n            .glass(RoundedCornerShape(24.dp))'
s=rd('main/component/MainServerPager.kt')
i=s.index('private fun ServerListItem(')
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .height(IntrinsicSize.Min)','.fillMaxWidth()\n            '+card+'\n            .height(IntrinsicSize.Min)')
wr('main/component/MainServerPager.kt',imports(s,'androidx.compose.foundation.shape.RoundedCornerShape com.v2ray.ang.ui.mobile.compose.glass'))
s=rd('compose/SettingsItem.kt')
i=s.index('private fun SettingsItemRow(')
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .then(','.fillMaxWidth()\n            '+card+'\n            .then(')
wr('compose/SettingsItem.kt',imports(s,'androidx.compose.foundation.background androidx.compose.ui.draw.clip androidx.compose.foundation.shape.RoundedCornerShape com.v2ray.ang.ui.mobile.compose.glass'))

# 4) remove upstream ad and update links
s=rd('main/component/MainDrawer.kt')
s=sub(s,'    MainDestination.Promotion,\n','')
s=sub(s,'    MainDestination.CheckUpdate,\n','')
wr('main/component/MainDrawer.kt',s)
print('ItachiNet design applied')

# 5) WireGuard as its own category
P='main/component/MainServerPager.kt'
s=rd(P)
s=sub(s,'rows = groupState.rows,','''rows = if (serverType == 0) groupState.rows else groupState.rows.filter {
            (it.profile.configType == com.v2ray.ang.enums.EConfigType.WIREGUARD) == (serverType == 2)
        },''')
s=sub(s,'canReorder = canReorder,\n','canReorder = canReorder && serverType == 0,\n')
s+='''
private var serverType by androidx.compose.runtime.mutableIntStateOf(0)

@Composable
internal fun ServerTypeBar() {
    androidx.compose.foundation.layout.Row(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp).glass(CircleShape).padding(4.dp)
    ) {
        listOf("همه", "V2Ray", "WireGuard").forEachIndexed { i, title ->
            Box(
                Modifier.weight(1f).clip(CircleShape)
                    .background(if (serverType == i) MaterialTheme.colorScheme.primary.copy(alpha = 0.35f) else androidx.compose.ui.graphics.Color.Transparent)
                    .clickable { serverType = i }
                    .padding(vertical = 8.dp),
                contentAlignment = Alignment.Center
            ) { Text(title, style = MaterialTheme.typography.labelLarge) }
        }
    }
}
'''
wr(P,imports(s,'androidx.compose.runtime.getValue androidx.compose.runtime.setValue'))
M='main/component/MainScreen.kt'
s=rd(M)
s=sub(s,'if (groups.size > 1) {','ServerTypeBar()\n                        if (groups.size > 1) {')
wr(M,s)
print('WireGuard category added')

# 6) no hardcoded Persian in other languages; V2Ray / WireGuard only; .conf upload
B_F='main/component/MainBottomBar.kt'
s=rd(B_F)
s=sub(s,'    Column(\n        modifier = modifier','    val fa = androidx.compose.ui.platform.LocalConfiguration.current.locales[0].language == "fa"\n    Column(\n        modifier = modifier')
s=sub(s,'if (isRunning) "متصل" else "قطع"','if (isRunning) (if (fa) "متصل" else "Connected") else (if (fa) "قطع" else "Disconnected")')
s=sub(s,'if (target == null) "خانه"','if (target == null) (if (fa) "خانه" else "Home")')
wr(B_F,s)
s=rd(P)
s=sub(s,'private var serverType by','internal var serverType by')
s=sub(s,'listOf("همه", "V2Ray", "WireGuard")','listOf("V2Ray", "WireGuard")')
a=s.index('rows = if (serverType == 0)'); z=s.index('selectedGuid = selectedGuid,',a)
s=s[:a]+'rows = groupState.rows.filter { it.profile.configType != com.v2ray.ang.enums.EConfigType.WIREGUARD },\n        '+s[z:]
wr(P,s)
s=rd(M)
s=sub(s,'ServerTypeBar()\n                        if (groups.size > 1) {','''ServerTypeBar()
                        if (serverType == 1) {
                            WireGuardPage(selectedGuid, bottomBarHeight, onAction)
                        } else {
                        if (groups.size > 1) {''')
i=s.index('MainBottomBar(\n                    displayText')
j=s.rindex('}',0,s.rindex('}',0,i))
s=s[:j]+'}\n                    '+s[j:]
wr(M,s)
wr('main/component/WireGuardPage.kt','''package com.v2ray.ang.ui.mobile.main.component

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.v2ray.ang.enums.EConfigType
import com.v2ray.ang.handler.AngConfigManager
import com.v2ray.ang.handler.MmkvManager
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction

private fun loadWireGuard() = MmkvManager.decodeAllServerList().distinct().mapNotNull { id ->
    MmkvManager.decodeServerConfig(id)?.takeIf { it.configType == EConfigType.WIREGUARD }?.let { id to it.remarks }
}

@Composable
internal fun WireGuardPage(selectedGuid: String?, bottom: Dp, onAction: (MainAction) -> Unit) {
    val context = LocalContext.current
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    var list by remember { mutableStateOf(loadWireGuard()) }
    var failed by remember { mutableStateOf(false) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            failed = try {
                val text = context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                AngConfigManager.importBatchConfig(text, "", true).first <= 0
            } catch (e: Exception) {
                true
            }
            list = loadWireGuard()
            onAction(MainAction.RefreshGroups)
        }
    }
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 12.dp, end = 12.dp, top = 6.dp, bottom = bottom + 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        item {
            Button(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(52.dp)) {
                Text(if (fa) "افزودن فایل ‎.conf" else "Add .conf file")
            }
            if (failed) Text(if (fa) "این فایل خوانده نشد" else "Could not read this file",
                color = MaterialTheme.colorScheme.error)
        }
        items(list, key = { it.first }) { (id, name) ->
            Row(
                Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp))
                    .clickable { onAction(MainAction.SelectServer(id)) }
                    .padding(horizontal = 18.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                RadioButton(selected = id == selectedGuid, onClick = { onAction(MainAction.SelectServer(id)) })
                Text(name, Modifier.weight(1f).padding(horizontal = 8.dp))
                TextButton(onClick = {
                    MmkvManager.removeServer(id)
                    list = loadWireGuard()
                    onAction(MainAction.RefreshGroups)
                }) { Text(if (fa) "حذف" else "Delete") }
            }
        }
    }
}
''')
print('fixes applied')
