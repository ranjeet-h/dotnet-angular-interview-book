# WinForms and WPF in brief

> Type: A · Level: Basic · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Many companies in India still run desktop apps for billing counters, hospital front desks, factory machines and bank branches. Most are built with WinForms or WPF. A full stack .NET developer often gets a ticket to fix one of them.

A common bug: the user clicks "Load", and the window freezes for 10 seconds with "Not Responding". Another: the app crashes with "Cross-thread operation not valid". Interviewers ask a few basic questions to check that you know how desktop UI threads work, and how WPF differs from WinForms.

## The idea in plain words

Think of a bank token counter with one clerk at the window.

- The clerk is the **UI thread**. Only the clerk may talk to customers, which means updating the screen.
- If the clerk walks to the back office to fetch a file, the window is empty. Customers think the counter is closed. That is a frozen UI.
- A good clerk sends a peon to fetch the file and keeps serving. The peon hands the file back to the clerk, not to the customer. That is `async` and `await`, or `Invoke`.

**WinForms (Windows Forms)** is the older .NET desktop UI framework. You drag controls onto a form and write event handlers. **WPF (Windows Presentation Foundation)** is the newer one. You describe the UI in XAML, a kind of XML, and connect it to data with **data binding**.

## How it works

**WinForms:**

1. `Application.Run(new MainForm())` starts a **message loop** on the UI thread. The message loop is a loop that takes clicks, key presses and paint requests from Windows, one by one.
2. Each control, like a `Button` or `DataGridView`, raises events. You write handlers like `SaveButton_Click`.
3. The designer writes layout code into `MainForm.Designer.cs`. Your logic goes into `MainForm.cs`. This is the **code-behind** style.
4. Only the UI thread may touch controls. From another thread, you must call `control.Invoke` or `BeginInvoke`.

**WPF:**

1. You write the window in XAML. Each XAML element becomes an object.
2. WPF draws with DirectX, so it scales well on high-DPI screens. It supports styles, templates and animation.
3. **Data binding** connects a control property to a property on a C# object. When the object changes, the screen updates.
4. The object must raise `PropertyChanged` from `INotifyPropertyChanged`. That is how WPF knows a value changed.
5. Most teams use the **MVVM** pattern: Model, View, ViewModel. The View is XAML. The ViewModel holds the screen's data and commands. The Model is the business data.
6. The UI thread has a **Dispatcher**. From another thread, you call `Dispatcher.Invoke` to update the screen.

```mermaid
flowchart LR
    V[View: XAML] -->|binding| VM[ViewModel: properties and commands]
    VM -->|PropertyChanged event| V
    VM --> M[Model and services]
    M --> API[Web API or SQL Server]
```

## Code you would write at work

**WinForms: load data without freezing the window** (.NET Framework 4.5 and later, or .NET 6 and later):

```csharp
private async void LoadButton_Click(object sender, EventArgs e) // async void is fine only for event handlers
{
    loadButton.Enabled = false; // stop double clicks
    try
    {
        // The UI thread is free while this waits, so the window stays responsive.
        string json = await _http.GetStringAsync("https://api.example.in/orders");
        ordersGrid.DataSource = JsonConvert.DeserializeObject<List<Order>>(json); // back on the UI thread here
    }
    catch (HttpRequestException ex)
    {
        MessageBox.Show("Could not load orders: " + ex.Message);
    }
    finally { loadButton.Enabled = true; }
}
```

**WinForms: update a control from a background thread:**

```csharp
private void ShowStatus(string text)
{
    if (statusLabel.InvokeRequired) // true when we are not on the UI thread
        statusLabel.BeginInvoke(new Action(() => statusLabel.Text = text));
    else
        statusLabel.Text = text;
}
```

**WPF with MVVM:** a ViewModel and the XAML that binds to it:

```csharp
public class OrderViewModel : INotifyPropertyChanged
{
    private string _customerName;
    public string CustomerName
    {
        get => _customerName;
        set { _customerName = value; OnPropertyChanged(); } // tells the view to refresh
    }

    public ICommand SaveCommand { get; } // set in the constructor, e.g. with a RelayCommand class

    public event PropertyChangedEventHandler PropertyChanged;
    private void OnPropertyChanged([CallerMemberName] string name = null) =>
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
}
```

```xml
<!-- The window's DataContext is an OrderViewModel -->
<StackPanel Margin="10">
  <TextBox Text="{Binding CustomerName, UpdateSourceTrigger=PropertyChanged}" />
  <Button Content="Save" Command="{Binding SaveCommand}" />
</StackPanel>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 1.0 to 4.8 | WinForms from the first version. WPF arrives in .NET Framework 3.0. Deploy with MSI installers or ClickOnce. | "Our desktop app was WinForms on .NET Framework, deployed with ClickOnce." |
| .NET Core 3.0 to .NET 5 | WinForms and WPF move to .NET Core, Windows only. The code mostly stays the same. | "Desktop apps can move to modern .NET, but they still run only on Windows." |
| .NET 6 to .NET 10 and later | Both are still supported, Windows only. The WinForms designer works for modern .NET projects in Visual Studio. MSIX is another way to package. | "For a new cross-platform app we would look at .NET MAUI or Avalonia, not WinForms or WPF." |
| Other options | **WinUI 3** (Windows App SDK) for modern Windows UI. **.NET MAUI** for Windows, Android, iOS and macOS. **Avalonia**, a community framework with XAML like WPF, for Windows, Linux and macOS. **Blazor Hybrid** to reuse web UI in a desktop shell. | "For a team that knows Angular and web, Blazor Hybrid or a web app may be simpler." |

## Interview questions

### Q1. What is the difference between WinForms and WPF?

**Say this first:** WinForms is older and event-driven, with a drag-and-drop designer and code-behind. WPF uses XAML, draws with DirectX and has strong data binding, so it fits the MVVM pattern. WPF is better for rich, styled UIs. WinForms is quick for simple data-entry screens.

<details>
<summary>Deeper answer</summary>

- **Drawing:** WinForms wraps native Windows controls and GDI+. WPF draws everything itself with DirectX, so it scales well and supports custom looks.
- **Layout:** WinForms mostly uses fixed positions and anchors. WPF uses layout panels like `Grid` and `StackPanel` that resize with the window.
- **Data binding:** WinForms has basic binding. WPF binding is central, with two-way binding, converters and validation.
- **Styling:** WPF has styles and templates. You can change how any control looks without changing its behaviour.

</details>

**Follow-ups:**
- Which would you choose for a new desktop app today?
- Can you host a WinForms control in WPF? (Yes, with `WindowsFormsHost`.)

**Avoid saying:** "WPF is for web apps." Both are Windows desktop only.

### Q2. Why does a desktop window freeze, and how do you fix it?

**Say this first:** The window freezes when slow work, like an API call or a big SQL query, runs on the UI thread. The UI thread cannot paint or handle clicks while it waits. The fix is `async` and `await`, so the UI thread is free during the wait.

<details>
<summary>Deeper answer</summary>

For I/O work, like HTTP or database calls, use the async APIs and `await` them. For CPU-heavy work, like parsing a big file, use `await Task.Run(...)` to move it off the UI thread. Never call `.Result` or `.Wait()` on a task from the UI thread. The task may need the UI thread to finish, so both wait forever. That is a **deadlock**. Old code used `BackgroundWorker` for the same goal.

</details>

**Follow-ups:**
- Why is `async void` allowed for event handlers?
- What does `ConfigureAwait(false)` do in a library used by a WinForms app?

**Avoid saying:** "Create a new thread for every click." It works but is harder to manage than `async` and `await`.

### Q3. What does "Cross-thread operation not valid" mean?

**Say this first:** It means code on a background thread tried to change a control. In WinForms, only the thread that created a control may touch it. Use `Invoke` or `BeginInvoke` to run the change on the UI thread. In WPF, use `Dispatcher.Invoke`.

<details>
<summary>Deeper answer</summary>

`InvokeRequired` tells you whether you are on another thread. `Invoke` waits for the UI thread to run the code. `BeginInvoke` queues it and returns at once. With `async` and `await` from the UI thread, code after `await` returns to the UI thread on its own. That is because of the **SynchronizationContext**, the object that knows how to post work back to the UI thread. So you rarely need `Invoke` in modern code.

</details>

**Follow-ups:**
- What is the difference between `Invoke` and `BeginInvoke`?
- What is the WPF `Dispatcher`?

**Avoid saying:** "Set `CheckForIllegalCrossThreadCalls = false`." It hides the error but leaves a real bug.

### Q4. What is MVVM?

**Say this first:** MVVM means Model, View, ViewModel. The View is the XAML screen. The ViewModel holds the data and commands for that screen, with no UI code. Data binding connects them, so you can unit test the ViewModel without a window.

<details>
<summary>Deeper answer</summary>

The ViewModel raises `PropertyChanged` when data changes. It exposes actions as `ICommand`, which buttons bind to. The View's code-behind stays almost empty. Libraries like the CommunityToolkit.Mvvm package, Prism and Caliburn.Micro give you base classes and commands. MVVM is close to how Angular components work. The template binds to component properties, and the component holds the logic.

</details>

**Follow-ups:**
- How is MVVM different from MVC?
- How do you open a dialog from a ViewModel without UI code? (a dialog service behind an interface)

**Avoid saying:** "MVVM means no code-behind at all." Small view-only code there is fine.

### Q5. What are the binding modes in WPF?

**Say this first:** OneWay goes from data to screen. TwoWay goes both ways, like a text box that edits data. OneTime sets the value once. OneWayToSource goes from screen to data only. Each control property has a default, and `TextBox.Text` defaults to TwoWay.

<details>
<summary>Deeper answer</summary>

`UpdateSourceTrigger` decides when a TwoWay binding writes back. For `TextBox.Text`, the default is `LostFocus`. Set it to `PropertyChanged` to update on every key press. Binding to a list needs `ObservableCollection<T>`, so the screen updates when items are added or removed. Binding errors do not crash the app. They show in the Visual Studio Output window, so check there when a binding "does nothing".

</details>

**Follow-ups:**
- What is a value converter? (`IValueConverter`)
- Why does a list not update when you add an item to a `List<T>`?

**Avoid saying:** "Binding updates the screen on its own for any property." The property must raise `PropertyChanged`.

### Q6. What is a dependency property?

**Say this first:** A dependency property is a special WPF property that supports binding, styles, animation and default values. WPF stores its value in a central system, not in a normal field. You need one when you build a custom control and want its property to be bindable.

<details>
<summary>Deeper answer</summary>

```csharp
public class Card : Control
{
    public static readonly DependencyProperty TitleProperty =
        DependencyProperty.Register(nameof(Title), typeof(string), typeof(Card),
                                    new PropertyMetadata(string.Empty));

    public string Title // normal wrapper; WPF binding calls GetValue and SetValue directly
    {
        get => (string)GetValue(TitleProperty);
        set => SetValue(TitleProperty, value);
    }
}
```

The value can come from many places: a local value, a style, a template, an animation or a parent's inherited value. WPF picks by a fixed priority order.

</details>

**Follow-ups:**
- What is an attached property? (like `Grid.Row`)
- Why should the wrapper property contain no extra logic?

**Avoid saying:** "It is a property that depends on another property." The name refers to the WPF property system.

### Q7. Can WinForms and WPF apps run on modern .NET and on Linux?

**Say this first:** They can run on modern .NET, from .NET Core 3.0 onwards, including .NET 8 and .NET 10. But they still run only on Windows. For Linux or Mac, you need another framework, like .NET MAUI, Avalonia or a web app.

<details>
<summary>Deeper answer</summary>

Moving a desktop app from .NET Framework to modern .NET is often easier than moving a web app. The UI code stays mostly the same. Watch for old dependencies: some third-party controls, WCF clients with advanced bindings, and `app.config` sections need changes. Check that your control vendor supports modern .NET. The GitHub Copilot upgrade agent can help with the project file changes. It replaces the older .NET Upgrade Assistant, which is now deprecated.

</details>

**Follow-ups:**
- What breaks when moving a WinForms app off .NET Framework?
- How would you deploy a modern .NET desktop app? (self-contained, MSIX or ClickOnce)

**Avoid saying:** ".NET Core is cross-platform, so WPF works on Linux now." The runtime is cross-platform; WPF is not.

## Mistakes in real projects

1. **Blocking calls on the UI thread.** The window freezes and shows "Not Responding". Fix: use `async` and `await`, or `Task.Run` for CPU work.
2. **`.Result` on a task in a click handler.** The app deadlocks. Fix: make the handler `async void` and `await` the task.
3. **Business logic in code-behind.** It cannot be tested or reused. Fix: move it to a ViewModel or service class.
4. **`List<T>` bound to a WPF list.** New items do not show. Fix: use `ObservableCollection<T>`.
5. **Connection strings in the client app.** Anyone can read them from `app.config`. Fix: call a Web API, and keep the database behind it.

## Compare with

| | WinForms | WPF |
| --- | --- | --- |
| UI defined in | Designer-generated C# | XAML |
| Drawing | Native controls, GDI+ | DirectX |
| Typical pattern | Events and code-behind | MVVM with data binding |
| Styling | Limited | Styles and templates |
| Back to UI thread | `Control.Invoke` | `Dispatcher.Invoke` |
| Runs on | Windows only | Windows only |

## Where I used this

- Did you ever fix or build a WinForms or WPF app? What did it do, and who used it?
- Did you face a frozen window or a cross-thread error? How did you fix it?
- Did the desktop app call SQL Server directly or a Web API? Would you change that now?
- If the app had to move to modern .NET, what would you check first?

## Remember this

- WinForms: events and code-behind. WPF: XAML, binding and MVVM.
- Only the UI thread may touch controls: `Invoke` in WinForms, `Dispatcher.Invoke` in WPF.
- Use `async` and `await` so the window never freezes; never `.Result` on the UI thread.
- WPF binding needs `INotifyPropertyChanged` and `ObservableCollection<T>`.
- Both run on modern .NET, but only on Windows.
