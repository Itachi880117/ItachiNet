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

# 7) usage bar, fastest-server button, title, ping colors, flapping crows
s=rd(P)
s=sub(s,'color = if (row.testDelayMillis < 0L) colorPingRed else colorPing,','''color = if (row.testDelayMillis < 0L) colorPingRed else if (row.testDelayMillis < 500L) colorPing
                        else if (row.testDelayMillis < 1200L) androidx.compose.ui.graphics.Color(0xFFFFC53D) else androidx.compose.ui.graphics.Color(0xFFFF6961),''')
wr(P,s)
T='main/component/MainTopBar.kt'
wr(T,sub(rd(T),'title = stringResource(R.string.title_server),','title = "ItachiNet",'))
wr('main/component/QuickPanel.kt','''package com.v2ray.ang.ui.mobile.main.component

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.unit.dp
import com.v2ray.ang.handler.MmkvManager
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction
import com.v2ray.ang.vm.MainViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
internal fun QuickPanel(groupId: String, vm: MainViewModel, isRunning: Boolean, onAction: (MainAction) -> Unit) {
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    val state by remember(groupId) { vm.serverGroupState(groupId) }.collectAsState()
    val info = remember(groupId, state.rows.size) { MmkvManager.decodeSubscription(groupId)?.usageInfo }
    val scope = rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    val gb = 1073741824.0
    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        if (info != null && (info.total > 0 || info.used > 0)) {
            Column(Modifier.width(170.dp).glass(RoundedCornerShape(18.dp)).padding(horizontal = 12.dp, vertical = 8.dp)) {
                Text(if (info.total > 0) "%.1f / %.1f GB".format(info.used / gb, info.total / gb) else "%.1f GB".format(info.used / gb),
                    style = MaterialTheme.typography.labelMedium)
                if (info.total > 0) LinearProgressIndicator(
                    progress = { (info.used.toFloat() / info.total).coerceIn(0f, 1f) },
                    modifier = Modifier.fillMaxWidth().padding(top = 6.dp))
                if (info.expire > 0) {
                    val days = ((info.expire - System.currentTimeMillis() / 1000) / 86400).coerceAtLeast(0)
                    Text(if (fa) "$days روز مانده" else "$days days left", style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        Spacer(Modifier.weight(1f))
        Button(enabled = !busy && state.rows.isNotEmpty(), onClick = {
            scope.launch {
                busy = true
                onAction(MainAction.TestRealAllServers)
                var waited = 0
                do { delay(1000); waited++ }
                while (waited < 30 && vm.serverGroupState(groupId).value.rows.any { it.testDelayMillis == 0L })
                vm.serverGroupState(groupId).value.rows.filter { it.testDelayMillis > 0L }
                    .minByOrNull { it.testDelayMillis }?.let {
                        onAction(MainAction.SelectServer(it.guid))
                        onAction(if (isRunning) MainAction.RestartService else MainAction.ToggleService)
                    }
                busy = false
            }
        }) { Text(if (busy) "…" else if (fa) "⚡ سریع‌ترین" else "⚡ Fastest") }
    }
}
''')
s=rd(M)
s=sub(s,'} else {\n                        if (groups.size > 1) {','''} else {
                        groups.getOrNull(pagerState.currentPage)?.let { QuickPanel(it.id, mainViewModel, isRunning, onAction) }
                        if (groups.size > 1) {''')
wr(M,s)
s=rd('compose/Theme.kt')
s=sub(s,'private fun Modifier.crowBackground(): Modifier = drawWithCache {','''@Composable
private fun Modifier.crowBackground(): Modifier {
    val time = rememberInfiniteTransition(label = "crows").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(5000, easing = LinearEasing)), label = "t")
    return drawWithCache {''')
s=sub(s,'val crow = PathParser().parsePathString(FLY).toPath()','''val crow = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
    val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()''')
s=sub(s,'spots.forEach { p ->','''spots.forEachIndexed { n, p ->
            val flap = kotlin.math.sin(time.value * 4f + n * 1.7f) * 0.7f + 0.3f
            val bob = kotlin.math.sin(time.value + n) * 8f''')
s=sub(s,'translate(p[0] * u, p[1] * u)','translate(p[0] * u, (p[1] + bob) * u)')
s=sub(s,'}) { drawPath(crow, Color.Black) }\n        }\n    }\n}','''}) {
                drawPath(crow, Color.Black)
                withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color.Black) }
            }
        }
    }
    }
}''')
s=imports(s,' '.join('androidx.compose.animation.core.'+x for x in 'LinearEasing animateFloat infiniteRepeatable rememberInfiniteTransition tween'.split()))
wr('compose/Theme.kt',s)
print('features added')

# 8) update all subscriptions once when the app opens
V=sys.argv[1]+'/V2rayNG/app/src/main/java/com/v2ray/ang/vm/MainViewModel.kt'
s=open(V,encoding='utf-8').read()
s=sub(s,'    // ---------- Action handler ----------','''    private var updatedOnOpen = false
    fun updateAllOnOpen() {
        if (updatedOnOpen) return
        updatedOnOpen = true
        updateSubscriptionsOnly(null)
    }

    // ---------- Action handler ----------''')
open(V,'w',encoding='utf-8').write(s)
s=rd(M)
s=sub(s,'    val latestGroups by rememberUpdatedState(groups)','''    LaunchedEffect(Unit) {
        kotlinx.coroutines.delay(1500)
        mainViewModel.updateAllOnOpen()
    }
    val latestGroups by rememberUpdatedState(groups)''')
wr(M,s)
print('auto update added')

# 9) official WireGuard engine for the WireGuard tab
G=sys.argv[1]+'/V2rayNG/app/build.gradle.kts'
open(G,'a',encoding='utf-8').write('\ndependencies {\n    implementation("com.wireguard.android:tunnel:1.0.20260102")\n}\n')
s=rd(M)
s=sub(s,'WireGuardPage(selectedGuid, bottomBarHeight, onAction)','WireGuardPage(bottomBarHeight, isRunning, onAction)')
wr(M,s)
wr('main/component/WireGuardPage.kt','''package com.v2ray.ang.ui.mobile.main.component

import android.app.Activity
import android.content.Context
import android.net.VpnService
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction
import com.wireguard.android.backend.GoBackend
import com.wireguard.android.backend.Tunnel
import com.wireguard.config.Config
import java.io.File
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private class WgTunnel(private val id: String) : Tunnel {
    override fun getName() = id
    override fun onStateChange(newState: Tunnel.State) {}
}

private object Wg {
    private var backend: GoBackend? = null
    private var active: WgTunnel? = null
    fun backend(c: Context) = backend ?: GoBackend(c.applicationContext).also { backend = it }
    fun activeName(c: Context): String? =
        active?.takeIf { backend(c).getState(it) == Tunnel.State.UP }?.getName()
    fun set(c: Context, file: File, up: Boolean) {
        active?.let { backend(c).setState(it, Tunnel.State.DOWN, null) }
        active = null
        if (up) {
            val config = file.inputStream().use { Config.parse(it) }
            val tunnel = WgTunnel("itachi")
            val named = WgTunnel(file.nameWithoutExtension)
            backend(c).setState(named, Tunnel.State.UP, config)
            active = named
        }
    }
}

private fun dir(c: Context) = File(c.filesDir, "wg").apply { mkdirs() }
private fun files(c: Context) = dir(c).listFiles()?.sortedBy { it.name }.orEmpty()

// WireGuard only accepts short ASCII tunnel names.
private fun safeName(raw: String) = raw.removeSuffix(".conf")
    .replace(Regex("[^a-zA-Z0-9_=+.-]"), "").take(15).ifEmpty { "wg" + System.currentTimeMillis() % 100000 }

@Composable
internal fun WireGuardPage(bottom: Dp, v2rayRunning: Boolean, onAction: (MainAction) -> Unit) {
    val context = LocalContext.current
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    val scope = rememberCoroutineScope()
    var list by remember { mutableStateOf(files(context)) }
    var active by remember { mutableStateOf(Wg.activeName(context)) }
    var error by remember { mutableStateOf<String?>(null) }
    var pending by remember { mutableStateOf<File?>(null) }

    fun toggle(file: File, up: Boolean) {
        scope.launch {
            error = null
            try {
                if (up && v2rayRunning) onAction(MainAction.ToggleService)
                withContext(Dispatchers.IO) { Wg.set(context, file, up) }
            } catch (e: Exception) {
                error = e.message ?: e.javaClass.simpleName
            }
            active = Wg.activeName(context)
        }
    }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        if (it.resultCode == Activity.RESULT_OK) pending?.let { f -> toggle(f, true) }
    }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            error = null
            try {
                val bytes = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }
                Config.parse(bytes.inputStream())
                val shown = context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
                    ?.use { if (it.moveToFirst()) it.getString(0) else null }
                File(dir(context), safeName(shown ?: "wg") + ".conf").writeBytes(bytes)
            } catch (e: Exception) {
                error = if (fa) "این فایل خوانده نشد" else "Could not read this file"
            }
            list = files(context)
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
            error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }
        items(list, key = { it.name }) { file ->
            val name = file.nameWithoutExtension
            Row(
                Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp)).padding(horizontal = 18.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(name, Modifier.weight(1f))
                TextButton(onClick = {
                    if (active == name) toggle(file, false)
                    file.delete()
                    list = files(context)
                }) { Text(if (fa) "حذف" else "Delete") }
                Switch(checked = active == name, onCheckedChange = { up ->
                    val ask = if (up) VpnService.prepare(context) else null
                    if (ask != null) {
                        pending = file
                        permission.launch(ask)
                    } else toggle(file, up)
                })
            }
        }
    }
}
''')
s=rd('main/component/WireGuardPage.kt').replace('            val tunnel = WgTunnel("itachi")\n','')
wr('main/component/WireGuardPage.kt',s)
print('official WireGuard engine added')

# 10) tolerate extra lines in .conf files and show why a file fails
W='main/component/WireGuardPage.kt'
s=rd(W)
s=sub(s,'private fun dir(c: Context)','''private val KNOWN = setOf("privatekey", "address", "dns", "listenport", "mtu", "includedapplications",
    "excludedapplications", "publickey", "presharedkey", "allowedips", "endpoint", "persistentkeepalive")

// The official parser rejects any key it does not know, so drop those lines and a leading BOM.
private fun clean(bytes: ByteArray): ByteArray = String(bytes, Charsets.UTF_8).removePrefix("\\uFEFF").lines()
    .map { it.substringBefore('#').trim() }
    .filter { it.startsWith("[") || it.substringBefore('=').trim().lowercase() in KNOWN }
    .joinToString("\\n").toByteArray()

private fun dir(c: Context)''')
s=sub(s,'val bytes = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }','''val raw = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }
                if (Regex("(?im)^\\\\s*(jc|jmin|jmax|s1|s2|h1|h2|h3|h4)\\\\s*=").containsMatchIn(String(raw)))
                    throw IllegalArgumentException("AmneziaWG")
                val bytes = clean(raw)''')
s=sub(s,'error = if (fa) "این فایل خوانده نشد" else "Could not read this file"','error = (if (fa) "این فایل خوانده نشد: " else "Could not read this file: ") + (e.message ?: e.toString())')
wr(W,s)
print('conf cleanup added')

# 11) round logo, solid controls, picture on connect card, crows on server cards, WireGuard ping
T='main/component/MainTopBar.kt'
s=rd(T)
s=sub(s,'Icon(painterResource(R.drawable.ic_menu_24dp), contentDescription = stringResource(R.string.acc_open_menu))','''androidx.compose.foundation.Image(
                        painterResource(R.drawable.itachi_icon),
                        contentDescription = stringResource(R.string.acc_open_menu),
                        modifier = Modifier.size(38.dp).clip(androidx.compose.foundation.shape.CircleShape),
                        contentScale = androidx.compose.ui.layout.ContentScale.Crop
                    )''')
wr(T,imports(s,'androidx.compose.foundation.layout.size androidx.compose.ui.draw.clip'))

s=rd(B_F)
s=sub(s,'.glass(RoundedCornerShape(30.dp))','''.clip(RoundedCornerShape(30.dp))
                .paint(painterResource(R.drawable.itachi_icon), sizeToIntrinsics = false,
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                    colorFilter = androidx.compose.ui.graphics.ColorFilter.tint(Color(0x8C000000),
                        androidx.compose.ui.graphics.BlendMode.SrcAtop))''')
s=sub(s,'.glass(CircleShape)','.clip(CircleShape)\n                .background(Color(0xFF17151B))')
wr(B_F,imports(s,'androidx.compose.ui.draw.paint'))

s=rd('compose/Theme.kt')
s+='''
// One flapping crow per card. The animation value is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(1400, easing = LinearEasing)), label = "w")
    return drawWithCache {
        val body = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
        val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()
        val k = size.height / 190f
        onDrawBehind {
            val flap = kotlin.math.sin(time.value) * 0.7f + 0.3f
            withTransform({
                translate(size.width * 0.58f, size.height * 0.2f)
                scale(k, k, pivot = Offset.Zero)
            }) {
                drawPath(body, Color(0x99000000))
                withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color(0x99000000)) }
            }
        }
    }
}
'''
wr('compose/Theme.kt',s)

s=rd(P)
i=s.index('private fun ServerListItem(')
s=s[:i]+sub(s[i:],'.glass(RoundedCornerShape(24.dp))','.glass(RoundedCornerShape(24.dp))\n            .crowCard()')
wr(P,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))

s=rd(W)
s=sub(s,'Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp))','Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp)).crowCard()')
s=sub(s,'private fun dir(c: Context)','''// Ping of the server host from the Endpoint line. It does not test the tunnel itself.
private fun ping(file: File): String = try {
    val host = file.readLines().first { it.startsWith("Endpoint", ignoreCase = true) }
        .substringAfter('=').trim().substringBeforeLast(':').removePrefix("[").removeSuffix("]")
    val process = ProcessBuilder("/system/bin/ping", "-c", "1", "-W", "2", host).redirectErrorStream(true).start()
    val output = process.inputStream.bufferedReader().readText()
    Regex("time=([0-9.]+)").find(output)?.let { "${it.groupValues[1].toFloat().toInt()} ms" } ?: "—"
} catch (e: Exception) {
    "—"
}

private fun dir(c: Context)''')
s=sub(s,'    val scope = rememberCoroutineScope()\n','    val scope = rememberCoroutineScope()\n    val pings = remember { mutableStateMapOf<String, String>() }\n')
s=sub(s,'                Text(name, Modifier.weight(1f))','''                Column(Modifier.weight(1f)) {
                    Text(name, maxLines = 1)
                    TextButton(contentPadding = PaddingValues(0.dp), onClick = {
                        pings[name] = "…"
                        scope.launch { pings[name] = withContext(Dispatchers.IO) { ping(file) } }
                    }) { Text(pings[name] ?: if (fa) "پینگ" else "Ping") }
                }''')
wr(W,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))
print('round 11 applied')

# 12) remove the side menu completely; the logo is only a picture
s=rd(T)
a=s.index('                IconButton(onClick = onMenuClick) {')
z=s.index('contentScale = androidx.compose.ui.layout.ContentScale.Crop',a)
z=s.index('\n                }\n',z)+len('\n                }\n')
s=s[:a]+'''                androidx.compose.foundation.Image(
                    painterResource(R.drawable.itachi_icon),
                    contentDescription = null,
                    modifier = Modifier.padding(horizontal = 8.dp).size(38.dp).clip(androidx.compose.foundation.shape.CircleShape),
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop
                )
'''+s[z:]
wr(T,imports(s,'androidx.compose.foundation.layout.padding'))
s=rd(M)
s=sub(s,'ModalNavigationDrawer(\n        drawerState = drawerState,','ModalNavigationDrawer(\n        drawerState = drawerState,\n        gesturesEnabled = false,')
wr(M,s)
print('side menu removed')

# 13) connect card: solid background with a flapping crow (the picture stretched the card to full screen)
s=rd(B_F)
a=s.index('.paint(painterResource(R.drawable.itachi_icon)')
end='androidx.compose.ui.graphics.BlendMode.SrcAtop))'
z=s.index(end,a)+len(end)
s=s[:a]+'.background(Color(0xFF1C1117))\n                .crowCard()'+s[z:]
wr(B_F,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))
print('connect card fixed')

# 14) several random crows per card, flying back and forth at an angle
s=rd('compose/Theme.kt')
a=s.index('// One flapping crow per card.')
s=s[:a]+'''// Random crows per card. Time is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(7000, easing = LinearEasing)), label = "w")
    // each crow: height, start phase, tilt in degrees, size, round trips per cycle
    val crows = remember {
        val r = kotlin.random.Random.Default
        List(r.nextInt(2, 5)) {
            floatArrayOf(0.15f + r.nextFloat() * 0.7f, r.nextFloat() * 6.28f, r.nextFloat() * 40f - 20f,
                0.5f + r.nextFloat() * 0.6f, r.nextInt(1, 3).toFloat())
        }
    }
    return drawWithCache {
        val body = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
        val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()
        val base = size.height / 260f
        onDrawBehind {
            crows.forEach { c ->
                val t = time.value * c[4] + c[1]
                val x = size.width * (0.5f + 0.42f * kotlin.math.sin(t))
                val right = kotlin.math.cos(t) > 0f
                val tilt = if (right) c[2] else -c[2]
                val y = size.height * c[0] + kotlin.math.sin(t) * size.height * 0.2f * (c[2] / 20f)
                val k = base * c[3]
                val flap = kotlin.math.sin(time.value * 9f + c[1]) * 0.7f + 0.3f
                withTransform({
                    translate(x, y)
                    rotate(tilt, pivot = Offset.Zero)
                    scale(if (right) -k else k, k, pivot = Offset.Zero)
                    translate(-100f, -70f)
                }) {
                    drawPath(body, Color(0x99000000))
                    withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color(0x99000000)) }
                }
            }
        }
    }
}
'''
s=imports(s,'androidx.compose.runtime.remember')
wr('compose/Theme.kt',s)
print('random crows added')

# 15) fewer and slower crows
s=rd('compose/Theme.kt')
s=sub(s,'tween(5000, easing = LinearEasing)), label = "t")','tween(10000, easing = LinearEasing)), label = "t")')
s=sub(s,'sin(time.value * 4f + n * 1.7f)','sin(time.value * 3f + n * 1.7f)')
a=s.index('val spots = listOf(');z=s.index('onDrawBehind',a)
s=s[:a]+'val spots = listOf(floatArrayOf(20f, 150f, .5f), floatArrayOf(300f, 360f, .5f), floatArrayOf(120f, 640f, .8f))\n    '+s[z:]
s=sub(s,'tween(7000, easing = LinearEasing)), label = "w")','tween(14000, easing = LinearEasing)), label = "w")')
s=sub(s,'List(r.nextInt(2, 5))','List(1)')
s=sub(s,'r.nextInt(1, 3).toFloat()','1f')
s=sub(s,'* 9f + c[1]','* 5f + c[1]')
wr('compose/Theme.kt',s)
print('calmer crows')

# 16) WireGuard subscription link with remaining traffic and time
s=rd(W)
s=sub(s,'private fun dir(c: Context)',r'''private class SubResult(val count: Int, val info: String)

// wireguard://PRIVATEKEY@host:port?publickey=..&address=..#name  ->  .conf text
private fun linkToConf(link: String): Pair<String, String> {
    val u = android.net.Uri.parse(link)
    fun q(k: String) = u.getQueryParameter(k)?.replace(' ', '+')
    val conf = buildString {
        appendLine("[Interface]")
        appendLine("PrivateKey = " + u.userInfo)
        appendLine("Address = " + (q("address") ?: "10.0.0.2/32"))
        appendLine("DNS = " + (q("dns") ?: "1.1.1.1"))
        q("mtu")?.let { appendLine("MTU = $it") }
        appendLine("[Peer]")
        appendLine("PublicKey = " + q("publickey"))
        q("presharedkey")?.let { appendLine("PresharedKey = $it") }
        appendLine("AllowedIPs = 0.0.0.0/0, ::/0")
        appendLine("Endpoint = " + u.encodedAuthority!!.substringAfterLast('@'))
        appendLine("PersistentKeepalive = 25")
    }
    return (u.fragment ?: "") to conf
}

// Accepts a plain .conf, several .conf blocks, wireguard:// links, or any of these in base64.
private fun parseSub(body: String): List<Pair<String, String>> {
    var text = body.trim().removePrefix("\uFEFF")
    if (!text.contains("[Interface]") && !text.contains("://")) {
        text = String(android.util.Base64.decode(text, android.util.Base64.DEFAULT))
    }
    if (text.contains("[Interface]")) {
        return text.split("[Interface]").drop(1).map { "" to "[Interface]$it" }
    }
    return text.lines().map { it.trim() }.filter { it.startsWith("wireguard://") }.map { linkToConf(it) }
}

private fun usageText(header: String?, fa: Boolean): String {
    if (header == null) return if (fa) "سرور حجم و زمان را اعلام نکرده" else "No usage info from server"
    val v = header.split(';').mapNotNull {
        val p = it.split('=')
        if (p.size == 2) p[1].trim().toDoubleOrNull()?.let { n -> p[0].trim().lowercase() to n } else null
    }.toMap()
    val gb = 1073741824.0
    val total = v["total"] ?: 0.0
    val left = (total - (v["upload"] ?: 0.0) - (v["download"] ?: 0.0)).coerceAtLeast(0.0)
    val traffic = if (total > 0) "%.1f / %.1f GB".format(left / gb, total / gb) else if (fa) "نامحدود" else "Unlimited"
    val expire = v["expire"] ?: 0.0
    val seconds = expire - System.currentTimeMillis() / 1000.0
    val time = if (expire <= 0) (if (fa) "نامحدود" else "Unlimited")
        else if (seconds <= 0) (if (fa) "تمام شده" else "Expired")
        else "${kotlin.math.ceil(seconds / 86400).toInt()} " + (if (fa) "روز" else "days")
    return (if (fa) "حجم باقی‌مانده: " else "Traffic left: ") + traffic + "\n" +
        (if (fa) "زمان باقی‌مانده: " else "Time left: ") + time
}

private fun updateSub(c: Context, url: String, fa: Boolean): SubResult {
    val con = java.net.URL(url).openConnection() as java.net.HttpURLConnection
    con.connectTimeout = 15000
    con.readTimeout = 15000
    con.setRequestProperty("User-Agent", "v2rayNG ItachiNet")
    try {
        check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
        val header = con.getHeaderField("subscription-userinfo")
        val body = con.inputStream.bufferedReader().readText()
        val items = parseSub(body).mapIndexed { i, (name, conf) ->
            val bytes = clean(conf.toByteArray())
            Config.parse(bytes.inputStream())
            safeName("sub${i + 1}_$name") to bytes
        }
        check(items.isNotEmpty()) { if (fa) "کانفیگ وایرگارد در این لینک نبود" else "No WireGuard config in this link" }
        // Old files are removed only after the new ones have been read successfully.
        dir(c).listFiles()?.filter { it.name.matches(Regex("sub[0-9]+_.*")) }?.forEach { it.delete() }
        items.forEach { (name, bytes) -> File(dir(c), "$name.conf").writeBytes(bytes) }
        return SubResult(items.size, usageText(header, fa))
    } finally {
        con.disconnect()
    }
}

@Composable
private fun SubscriptionBox(fa: Boolean, onUpdated: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val prefs = remember { context.getSharedPreferences("wg_sub", Context.MODE_PRIVATE) }
    var url by remember { mutableStateOf(prefs.getString("url", "").orEmpty()) }
    var info by remember { mutableStateOf(prefs.getString("info", "").orEmpty()) }
    var error by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }

    Column(Modifier.fillMaxWidth().padding(top = 8.dp).glass(RoundedCornerShape(24.dp)).padding(14.dp)) {
        OutlinedTextField(value = url, onValueChange = { url = it }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), label = { Text(if (fa) "لینک ساب" else "Subscription link") })
        Button(enabled = !busy && url.isNotBlank(), modifier = Modifier.fillMaxWidth().padding(top = 8.dp), onClick = {
            busy = true
            error = ""
            scope.launch {
                try {
                    val link = url.trim()
                    val result = withContext(Dispatchers.IO) { updateSub(context, link, fa) }
                    info = result.info
                    prefs.edit().putString("url", link).putString("info", info).apply()
                    onUpdated()
                } catch (e: Exception) {
                    error = e.message ?: e.javaClass.simpleName
                }
                busy = false
            }
        }) { Text(if (busy) "…" else if (fa) "دریافت و به‌روزرسانی" else "Update") }
        if (info.isNotEmpty()) Text(info, Modifier.padding(top = 8.dp))
        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)
    }
}

private fun dir(c: Context)''')
s=sub(s,'error?.let { Text(it, color = MaterialTheme.colorScheme.error) }','error?.let { Text(it, color = MaterialTheme.colorScheme.error) }\n            SubscriptionBox(fa) { list = files(context) }')
wr(W,s)
print('WireGuard subscription added')

# 17) minimal buttons: outline or text only, smaller switch and tab bars
s=rd(W)
s=sub(s,'Button(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(52.dp)) {','OutlinedButton(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(40.dp)) {')
s=sub(s,'Button(enabled = !busy && url.isNotBlank(), modifier = Modifier.fillMaxWidth().padding(top = 8.dp),','TextButton(enabled = !busy && url.isNotBlank(), modifier = Modifier.align(Alignment.End),')
wr(W,s)
Q='main/component/QuickPanel.kt'
wr(Q,sub(rd(Q),'Button(enabled = !busy && state.rows.isNotEmpty(),','TextButton(enabled = !busy && state.rows.isNotEmpty(),'))
s=rd(B_F)
s=sub(s,'Modifier.scale(1.3f).semantics','Modifier.semantics')
s=sub(s,'.padding(horizontal = 20.dp, vertical = 16.dp),','.padding(horizontal = 20.dp, vertical = 12.dp),')
s=sub(s,'.padding(6.dp)','.padding(4.dp)')
s=sub(s,'.padding(vertical = 8.dp),','.padding(vertical = 4.dp),')
wr(B_F,s)
wr(P,sub(rd(P),'.padding(vertical = 8.dp),\n                contentAlignment','.padding(vertical = 5.dp),\n                contentAlignment'))
print('minimal buttons')

# 18) one continuous background: see-through top bar and list rows, no divider lines
C='compose/Components.kt'
s=rd(C)
clear='androidx.compose.ui.graphics.Color.Transparent'
s=sub(s,'containerColor = MaterialTheme.colorScheme.surface,\n                titleContentColor',f'containerColor = {clear},\n                scrolledContainerColor = {clear},\n                titleContentColor')
for name in ('fun ReorderableListItem(','fun ReorderableGridItem('):
    i=s.index(name)
    s=s[:i]+sub(s[i:],'Surface(\n',f'Surface(\n        color = {clear},\n        contentColor = MaterialTheme.colorScheme.onSurface,\n')
wr(C,s)
s=rd(P)
assert 'ItemDivider()\n' in s
wr(P,s.replace('ItemDivider()\n','\n'))
print('one background')

# 19) saved WireGuard subscriptions (several), auto update, full names, report skipped configs
s=rd(W)
a=s.index('private class SubResult');u0=s.index('private fun usageText(');u1=s.index('private fun updateSub(');z=s.index('private fun dir(c: Context)')
parse=r'''private var subVersion by mutableIntStateOf(0)
private var autoUpdated = false

private fun subPrefs(c: Context) = c.getSharedPreferences("wg_sub", Context.MODE_PRIVATE)

private fun label(c: Context, file: String): String {
    subVersion // redraw names after an update
    return subPrefs(c).getString("name:$file", null) ?: file
}

// wireguard://KEY@host:port?publickey=..&address=..#name  ->  name and .conf text
private fun linkToConf(link: String): Pair<String, String> {
    val body = link.substringAfter("://")
    val name = android.net.Uri.decode(body.substringAfter('#', ""))
    val main = body.substringBefore('#')
    val head = main.substringBefore('?')
    val q = main.substringAfter('?', "").split('&').associate {
        it.substringBefore('=').lowercase() to android.net.Uri.decode(it.substringAfter('=', ""))
    }
    val conf = buildString {
        appendLine("[Interface]")
        appendLine("PrivateKey = " + android.net.Uri.decode(head.substringBeforeLast('@')))
        appendLine("Address = " + (q["address"] ?: "10.0.0.2/32"))
        appendLine("DNS = " + (q["dns"] ?: "1.1.1.1"))
        q["mtu"]?.let { appendLine("MTU = $it") }
        appendLine("[Peer]")
        appendLine("PublicKey = " + (q["publickey"] ?: q["public_key"] ?: ""))
        q["presharedkey"]?.let { appendLine("PresharedKey = $it") }
        appendLine("AllowedIPs = 0.0.0.0/0, ::/0")
        appendLine("Endpoint = " + head.substringAfterLast('@').trimEnd('/'))
        appendLine("PersistentKeepalive = 25")
    }
    return name to conf
}

// Returns (name, conf or link). Every non-empty link line is kept, so nothing disappears silently.
private fun parseSub(body: String): List<Pair<String, String>> {
    var text = body.trim().removePrefix("\uFEFF")
    if (!text.contains("[Interface]") && !text.contains("://")) {
        text = String(android.util.Base64.decode(text, android.util.Base64.DEFAULT))
    }
    if (text.contains("[Interface]")) {
        return text.split("[Interface]").drop(1).map { "" to "[Interface]$it" }
    }
    return text.lines().map { it.trim() }.filter { it.contains("://") }.map {
        android.net.Uri.decode(it.substringAfter('#', "")) to it
    }
}

'''
rest=r'''private fun loadSubs(c: Context): List<org.json.JSONObject> {
    val p = subPrefs(c)
    val saved = p.getString("subs", null)
    if (saved != null) {
        val arr = org.json.JSONArray(saved)
        return List(arr.length()) { arr.getJSONObject(it) }
    }
    val old = p.getString("url", "").orEmpty()
    return if (old.isEmpty()) emptyList() else listOf(newSub(1, old))
}

private fun newSub(id: Int, url: String) = org.json.JSONObject().put("id", id).put("url", url)
    .put("name", android.net.Uri.parse(url).host ?: "Sub $id").put("info", "")

private fun saveSubs(c: Context, subs: List<org.json.JSONObject>) {
    subPrefs(c).edit().putString("subs", org.json.JSONArray(subs).toString()).apply()
}

private fun removeFiles(c: Context, id: Int) {
    dir(c).listFiles()?.filter { it.name.startsWith("s${id}_") }?.forEach { it.delete() }
}

private fun updateSub(c: Context, sub: org.json.JSONObject, fa: Boolean): String {
    val con = java.net.URL(sub.getString("url")).openConnection() as java.net.HttpURLConnection
    con.connectTimeout = 15000
    con.readTimeout = 15000
    con.setRequestProperty("User-Agent", "v2rayNG ItachiNet")
    try {
        check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
        val header = con.getHeaderField("subscription-userinfo")
        val skipped = mutableListOf<String>()
        val items = parseSub(con.inputStream.bufferedReader().readText()).mapIndexedNotNull { i, (name, raw) ->
            val title = name.ifEmpty { "Config ${i + 1}" }
            try {
                val scheme = raw.substringBefore("://").lowercase()
                val conf = if (raw.startsWith("[")) raw else {
                    require(scheme == "wireguard" || scheme == "wg") { "$scheme://" }
                    linkToConf(raw).second
                }
                val bytes = clean(conf.toByteArray())
                Config.parse(bytes.inputStream())
                title to bytes
            } catch (e: Exception) {
                skipped.add("$title (${e.message ?: e.javaClass.simpleName})")
                null
            }
        }
        check(items.isNotEmpty()) { skipped.firstOrNull() ?: if (fa) "کانفیگی در این لینک نبود" else "No config in this link" }
        val id = sub.getInt("id")
        removeFiles(c, id)
        dir(c).listFiles()?.filter { it.name.matches(Regex("sub[0-9]+_.*")) }?.forEach { it.delete() }
        val edit = subPrefs(c).edit()
        items.forEachIndexed { i, (title, bytes) ->
            val file = "s${id}_" + "${i + 1}".padStart(3, '0')
            File(dir(c), "$file.conf").writeBytes(bytes)
            edit.putString("name:$file", title)
        }
        edit.apply()
        val count = (if (fa) "تعداد کانفیگ: " else "Configs: ") + items.size
        val lost = if (skipped.isEmpty()) "" else
            "\n" + (if (fa) "خوانده نشد: " else "Skipped: ") + skipped.joinToString("، ")
        return usageText(header, fa) + "\n" + count + lost
    } finally {
        con.disconnect()
    }
}

@Composable
private fun SubscriptionBox(fa: Boolean, onUpdated: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var subs by remember { mutableStateOf(loadSubs(context)) }
    var url by remember { mutableStateOf("") }
    var error by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }

    fun refresh(targets: List<org.json.JSONObject>) {
        if (busy) return
        busy = true
        error = ""
        scope.launch {
            for (sub in targets) {
                try {
                    val info = withContext(Dispatchers.IO) { updateSub(context, sub, fa) }
                    sub.put("info", info)
                    subs = subs.filter { it.getInt("id") != sub.getInt("id") } + sub
                    subs = subs.sortedBy { it.getInt("id") }
                    saveSubs(context, subs)
                    subVersion++
                    onUpdated()
                } catch (e: Exception) {
                    error = sub.getString("name") + ": " + (e.message ?: e.javaClass.simpleName)
                }
            }
            busy = false
        }
    }

    LaunchedEffect(Unit) {
        if (!autoUpdated && subs.isNotEmpty()) {
            autoUpdated = true
            refresh(subs)
        }
    }

    Column(Modifier.fillMaxWidth().padding(top = 8.dp).glass(RoundedCornerShape(24.dp)).padding(14.dp)) {
        subs.forEach { sub ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(sub.getString("name"), Modifier.weight(1f), maxLines = 1)
                TextButton(enabled = !busy, onClick = { refresh(listOf(sub)) }) { Text(if (fa) "آپدیت" else "Update") }
                TextButton(enabled = !busy, onClick = {
                    removeFiles(context, sub.getInt("id"))
                    subs = subs.filter { it !== sub }
                    saveSubs(context, subs)
                    onUpdated()
                }) { Text(if (fa) "حذف" else "Delete") }
            }
            Text(sub.getString("info"), style = MaterialTheme.typography.bodySmall)
        }
        OutlinedTextField(value = url, onValueChange = { url = it }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), label = { Text(if (fa) "افزودن لینک ساب" else "Add subscription link") })
        TextButton(enabled = !busy && url.isNotBlank(), modifier = Modifier.align(Alignment.End), onClick = {
            val link = url.trim()
            val old = subs.firstOrNull { it.getString("url") == link }
            val sub = old ?: newSub((subs.maxOfOrNull { it.getInt("id") } ?: 0) + 1, link)
            if (old == null) {
                subs = subs + sub
                saveSubs(context, subs)
            }
            url = ""
            refresh(listOf(sub))
        }) { Text(if (busy) "…" else if (fa) "ذخیره و دریافت" else "Save") }
        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)
    }
}

'''
s=s[:a]+parse+s[u0:u1]+rest+s[z:]
s=sub(s,'Text(name, maxLines = 1)\n','Text(label(context, name), maxLines = 1)\n')
wr(W,s)
print('saved subscriptions added')

# 20) one slim bottom bar instead of the big connect card + tab bar; tighter WireGuard cards
s=rd(B_F)
s=s[:s.index('@Composable\nfun MainBottomBar(')]+r'''@Composable
fun MainBottomBar(
    displayText: String,
    isRunning: Boolean,
    isDarkTheme: Boolean,
    onAction: (MainAction) -> Unit,
    modifier: Modifier = Modifier,
    onNavigate: (MainDestination) -> Unit = {}
) {
    val fa = androidx.compose.ui.platform.LocalConfiguration.current.locales[0].language == "fa"
    val wireGuard = serverType == 1 // WireGuard cards have their own switches
    val label = stringResource(if (isRunning) R.string.acc_stop else R.string.acc_start)

    @Composable
    fun nav(target: MainDestination) {
        androidx.compose.material3.IconButton(onClick = { onNavigate(target) }) {
            Icon(painterResource(target.iconRes), contentDescription = stringResource(target.labelRes),
                tint = Color(0xFFA1A1A8))
        }
    }

    Row(
        modifier = modifier
            .widthIn(max = 480.dp)
            .fillMaxWidth()
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(CircleShape)
            .background(Color(0xF217151B))
            .border(1.dp, Color(0x26FFFFFF), CircleShape)
            .padding(horizontal = 6.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        nav(MainDestination.Subscriptions)
        Column(
            Modifier.weight(1f)
                .clickable(enabled = !wireGuard) { onAction(MainAction.TestCurrentServer) }
                .padding(horizontal = 8.dp)
        ) {
            Text(
                if (wireGuard) "WireGuard"
                else if (isRunning) (if (fa) "متصل" else "Connected")
                else (if (fa) "قطع" else "Disconnected"),
                style = MaterialTheme.typography.titleSmall, maxLines = 1
            )
            if (!wireGuard) Text(displayText, style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        if (!wireGuard) androidx.compose.foundation.layout.Box(
            modifier = Modifier.size(48.dp).clip(CircleShape)
                .background(if (isRunning) Color(0xFFD7192A) else Color(0xFF3A3A42))
                .clickable { onAction(MainAction.ToggleService) }
                .semantics { contentDescription = label },
            contentAlignment = Alignment.Center
        ) {
            if (isRunning) androidx.compose.foundation.layout.Box(Modifier.size(16.dp).background(Color.White))
            else Icon(painterResource(R.drawable.ic_play_24dp), contentDescription = null, tint = Color.White)
        }
        nav(MainDestination.Settings)
    }
}
'''
wr(B_F,imports(s,'androidx.compose.foundation.border androidx.compose.foundation.layout.size'))
s=rd(W)
s=sub(s,'.crowCard().padding(horizontal = 18.dp, vertical = 10.dp)','.crowCard().padding(horizontal = 16.dp, vertical = 2.dp)')
wr(W,s)
print('slim bottom bar')

# 21) show the IP line again; hide groups that have no subscription link
s=rd(B_F)
s=sub(s,'color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow','color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 3, overflow')
s=sub(s,'.clip(CircleShape)\n            .background(Color(0xF217151B))\n            .border(1.dp, Color(0x26FFFFFF), CircleShape)',
    '.clip(RoundedCornerShape(32.dp))\n            .background(Color(0xF217151B))\n            .border(1.dp, Color(0x26FFFFFF), RoundedCornerShape(32.dp))')
wr(B_F,s)
s=rd(M)
found=list(re.finditer(r'(?m)^([ \t]*)val groups\b(?=\s*(?:by|=|:)).*\n',s))
assert len(found)==1,f'groups declaration found {len(found)} times'
m=found[0]
# end of the declaration = next line with the same indentation
nxt=re.compile(rf'(?m)^{m[1]}(?![ \t)\]}}.?\n])').search(s,m.end())
assert nxt,'end of groups declaration not found'
# Without any subscription keep every group, so manual configs stay reachable.
new=(m[1]+'val groups = allGroups.filter { !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }\n'
     +m[1]+'    .ifEmpty { allGroups }\n')
s=s[:m.start()]+m[0].replace('val groups','val allGroups',1)+s[m.end():nxt.start()]+new+s[nxt.start():]
wr(M,imports(s,'com.v2ray.ang.handler.MmkvManager'))
print('IP line and default group fixed')

# 22) show the update result: copy the object so Compose redraws, add the time, errors on top
s=rd(W)
s=sub(s,'sub.put("info", info)\n','''val time = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.US).format(java.util.Date())
                    val updated = org.json.JSONObject(sub.toString())
                        .put("info", info + "\\n" + (if (fa) "آخرین آپدیت: " else "Updated: ") + time)
''')
s=sub(s,'subs = subs.filter { it.getInt("id") != sub.getInt("id") } + sub\n','subs = subs.filter { it.getInt("id") != sub.getInt("id") } + updated\n')
err='        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)\n'
s=sub(s,err,'')
s=sub(s,'        subs.forEach { sub ->\n',err+'        if (busy) Text(if (fa) "در حال دریافت…" else "Updating…")\n        subs.forEach { sub ->\n')
wr(W,s)
print('update result visible')

# 23) full-width usage card with the fastest button inside
s=rd(Q)
a=s.index('    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp')
b=s.index('TextButton(enabled = !busy',a)
end='else "⚡ Fastest") }\n'
e=s.index(end,b)+len(end)
button=s[b:e]
s=s[:a]+'''    val fastest: @Composable () -> Unit = {
        '''+button+'''    }
    if (info == null || (info.total <= 0 && info.used <= 0)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), horizontalArrangement = Arrangement.End) { fastest() }
    } else {
        val limited = info.total > 0
        val used = if (limited) (info.used.toFloat() / info.total).coerceIn(0f, 1f) else 0f
        val days = ((info.expire - System.currentTimeMillis() / 1000) / 86400).coerceAtLeast(0)
        val dim = MaterialTheme.colorScheme.onSurfaceVariant
        val big = MaterialTheme.typography.headlineSmall.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.Bold)
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)
            .glass(RoundedCornerShape(24.dp)).padding(start = 18.dp, end = 12.dp, top = 14.dp, bottom = 4.dp)) {
            Row(Modifier.fillMaxWidth().padding(end = 6.dp)) {
                Column(Modifier.weight(1f)) {
                    Text(if (fa) (if (limited) "حجم باقی‌مانده" else "حجم مصرفی") else (if (limited) "Data left" else "Data used"),
                        style = MaterialTheme.typography.labelMedium, color = dim)
                    Text("%.1f GB".format((if (limited) (info.total - info.used).coerceAtLeast(0) else info.used) / gb), style = big)
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text(if (fa) "زمان" else "Time left", style = MaterialTheme.typography.labelMedium, color = dim)
                    Text(if (info.expire <= 0) "∞" else if (fa) "$days روز" else "$days days", style = big)
                }
            }
            if (limited) Box(Modifier.padding(top = 10.dp, end = 6.dp).fillMaxWidth().height(8.dp)
                .clip(RoundedCornerShape(4.dp)).background(androidx.compose.ui.graphics.Color(0x26FFFFFF))) {
                Box(Modifier.fillMaxWidth(used).fillMaxHeight().background(MaterialTheme.colorScheme.primary))
            }
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(if (!limited) "" else (if (fa) "مصرف: " else "Used: ") + "%.1f / %.1f GB".format(info.used / gb, info.total / gb),
                    Modifier.weight(1f), style = MaterialTheme.typography.labelMedium, color = dim)
                fastest()
            }
        }
    }
}
'''
wr(Q,imports(s,'androidx.compose.foundation.background androidx.compose.ui.draw.clip'))
print('usage card widened')

# 24) solid red "Add .conf" button; ask the subscription as several clients and keep the fullest answer
s=rd(W)
s,n=re.subn(r'OutlinedButton\((onClick = \{ picker\.launch[^\n]*)\) \{\n',
    lambda m:'androidx.compose.material3.Button('+m[1]+', colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = androidx.compose.ui.graphics.Color(0xFFD7192A), contentColor = androidx.compose.ui.graphics.Color.White)) {\n',s)
assert n==1,'conf button'
a=s.index('    val con = java.net.URL(sub.getString("url"))')
end='val header = con.getHeaderField("subscription-userinfo")\n'
z=s.index(end,a)+len(end)
s=s[:a]+'    val (header, body) = fetchSub(sub.getString("url"))\n    try {\n'+s[z:]
s=sub(s,'parseSub(con.inputStream.bufferedReader().readText())','parseSub(body)')
s=sub(s,'        con.disconnect()\n','')
s=sub(s,'private fun updateSub(',r'''// Some panels send a different list to each client, so try a few and keep the biggest.
private fun fetchSub(url: String): Pair<String?, String> {
    var best: Pair<String?, String>? = null
    var most = -1
    var failure: Exception? = null
    for (agent in listOf("v2rayNG ItachiNet", "WireGuard", "Hiddify")) {
        try {
            val con = java.net.URL(url).openConnection() as java.net.HttpURLConnection
            con.connectTimeout = 15000
            con.readTimeout = 15000
            con.setRequestProperty("User-Agent", agent)
            try {
                check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
                val header = con.getHeaderField("subscription-userinfo")
                val body = con.inputStream.bufferedReader().readText()
                val count = runCatching {
                    parseSub(body).count {
                        it.second.startsWith("[") || it.second.startsWith("wireguard://") || it.second.startsWith("wg://")
                    }
                }.getOrDefault(0)
                if (count > most) {
                    most = count
                    best = header to body
                }
            } finally {
                con.disconnect()
            }
        } catch (e: Exception) {
            failure = e
        }
    }
    return best ?: throw failure!!
}

private fun updateSub(''')
wr(W,s)
print('conf button and fuller subscription')

# 25) solid red "Fastest" button; solid bottom bar with small flying crows
s=rd(Q)
assert s.count('TextButton(enabled = !busy')==1,'fastest button'
wr(Q,s.replace('TextButton(enabled = !busy','androidx.compose.material3.Button(colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = androidx.compose.ui.graphics.Color(0xFFD7192A), contentColor = androidx.compose.ui.graphics.Color.White), enabled = !busy'))
s=sub(rd(B_F),'.background(Color(0xF217151B))','.barCrows()')
s+=r'''
private const val BAR_CROW = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Opaque red bar with nine small crows flying to the left. Only the drawing is repeated, not the layout.
@Composable
private fun Modifier.barCrows(): Modifier {
    val crow = remember { PathParser().parsePathString(BAR_CROW).toPath() }
    val time = rememberInfiniteTransition(label = "crows").animateFloat(
        0f, 1f, infiniteRepeatable(tween(14000, easing = LinearEasing)), label = "time")
    return drawBehind {
        drawRect(Brush.horizontalGradient(listOf(Color(0xFF2A080E), Color(0xFF741420), Color(0xFF2A080E))))
        val t = time.value
        for (i in 0 until 9) {
            val speed = 1 + i % 3
            val way = (i * 0.137f + t * speed) % 1f
            val x = (1f - way) * (size.width + 60.dp.toPx()) - 30.dp.toPx()
            val y = size.height * (0.05f + (i * 0.31f) % 0.7f)
            val k = (13 + i % 4 * 4).dp.toPx() / 200f
            val flap = 0.7f + 0.3f * kotlin.math.sin((t * 28 + i * 0.17f) * 6.2832f)
            withTransform({
                translate(x, y)
                scale(k, k, pivot = Offset.Zero)
                scale(1f, flap, pivot = Offset(100f, 75f))
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
wr(B_F,imports(s,' '.join('androidx.compose.'+x for x in 'animation.core.LinearEasing animation.core.animateFloat animation.core.infiniteRepeatable animation.core.rememberInfiniteTransition animation.core.tween runtime.Composable runtime.remember ui.draw.drawBehind ui.geometry.Offset ui.graphics.Brush ui.graphics.drawscope.withTransform ui.graphics.vector.PathParser'.split())))
print('fastest button and crow bar')

# 27) server cards look like the bottom bar
s=rd('compose/Theme.kt')
s=s[:s.index('// Random crows per card.')]+r'''private const val CARD_CROW = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Dark red card with small flying crows. Time is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val crow = remember { PathParser().parsePathString(CARD_CROW).toPath() }
    // Each card draws its own flock: x start, height, size, speed, flap phase, tilt, direction.
    val flock = remember {
        val r = kotlin.random.Random.Default
        val left = r.nextBoolean()
        List(r.nextInt(3, 9)) {
            floatArrayOf(r.nextFloat(), 0.03f + r.nextFloat() * 0.75f, 11f + r.nextFloat() * 17f,
                r.nextInt(1, 4).toFloat(), r.nextFloat() * 6.28f, r.nextFloat() * 30f - 15f,
                if (r.nextInt(4) == 0) (if (left) 1f else -1f) else (if (left) -1f else 1f))
        }
    }
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 1f, infiniteRepeatable(tween(22000, easing = LinearEasing)), label = "w")
    return drawBehind {
        drawRect(Brush.horizontalGradient(listOf(Color(0xFF1E060A), Color(0xFF551019), Color(0xFF1E060A))))
        val t = time.value
        flock.forEach { c ->
            val way = (c[0] + t * c[3]) % 1f
            val right = c[6] > 0f
            val x = (if (right) way else 1f - way) * (size.width + 60.dp.toPx()) - 30.dp.toPx()
            val y = size.height * c[1]
            val k = c[2].dp.toPx() / 200f
            val flap = 0.7f + 0.3f * kotlin.math.sin(t * 40f * 6.2832f + c[4])
            withTransform({
                translate(x, y)
                rotate(if (right) -c[5] else c[5], pivot = Offset.Zero)
                scale(if (right) -k else k, k, pivot = Offset.Zero)
                translate(-100f, -75f)
                scale(1f, flap, pivot = Offset(100f, 75f))
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
wr('compose/Theme.kt',imports(s,'androidx.compose.ui.draw.drawBehind'))

# white Ping / Delete on the red WireGuard cards
s=rd(W)
a=s.index('.crowCard()'); z=s.index('Switch(',a)
s=s[:a]+s[a:z].replace('TextButton(','TextButton(colors = androidx.compose.material3.ButtonDefaults.textButtonColors(contentColor = androidx.compose.ui.graphics.Color.White), ')+s[z:]
wr(W,s)
print('red crow cards')

# 28) select a visible group when the selected one is hidden; fetch a newly added subscription at once
s=rd(M)
s=sub(s,'        if (groups.isEmpty()) return@LaunchedEffect\n','''        if (groups.isEmpty()) return@LaunchedEffect
        if (groups.none { it.id == uiState.selectedGroupId }) {
            onAction(MainAction.SelectGroup(groups[0].id))
        }
''')
s=sub(s,'    val latestGroups by rememberUpdatedState(groups)','''    var knownSubs by remember { mutableStateOf<Set<String>?>(null) }
    LaunchedEffect(groups) {
        if (groups.isEmpty()) return@LaunchedEffect
        val now = groups.filter { !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }.map { it.id }.toSet()
        val before = knownSubs
        knownSubs = now
        if (before != null && (now - before).isNotEmpty()) onAction(MainAction.UpdateSubscriptions)
    }
    val latestGroups by rememberUpdatedState(groups)''')
wr(M,s)
print('hidden group selection fixed')
